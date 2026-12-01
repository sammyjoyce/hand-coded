#!/usr/bin/env python3
"""Validate hand-coded scaffold files against Agent Skill guardrails.

Usage:
  python3 scripts/check_scaffold.py --mode impl path/to/file.ts [...]
  python3 scripts/check_scaffold.py --mode test path/to/file.test.ts [...]

Exit codes:
  0 - All checks passed (warnings may still be printed)
  1 - One or more guardrail violations found
  2 - Usage error, or a file that cannot be read as UTF-8 text
"""

from __future__ import annotations

import argparse
import enum
import re
import sys
from pathlib import Path


class Kind(enum.Enum):
    """What one source line holds."""

    PROSE = "comment or docstring text"
    CODE = "code"
    OTHER = "blank line, or the inside of a multi-line string literal"


LINE_COMMENT_RE = re.compile(r"^\s*(?://|#(?!!?\[)|\*|--)")
BLOCK_COMMENT_OPEN_RE = re.compile(r"^\s*/\*")
TRIPLE_QUOTE_RE = re.compile(r"(?<![\'\"`\\])(?:\"{3}|\'{3})")
DOCSTRING_OPEN_RE = re.compile(r"^\s*[A-Za-z]{0,2}(?:\"{3}|\'{3})")
TRAILING_COMMENT_RE = re.compile(r"(?://|#).*$")

PSEUDOCODE_RE = re.compile(
    r"\b("
    r"create an? (?:empty )?(?:map|dict|list|array|set|object)"
    r"|initialize an? "
    r"|loop (?:over|through)"
    r"|iterate (?:over|through)"
    r"|for each (?:item|element|entry|record)"
    r"|if .+ then "
    r"|(?:append|push) .+ to "
    r"|increment (?:the )?(?:counter|count|index)"
    r"|return (?:true|false|null|none) if "
    r")\b",
    re.IGNORECASE,
)

# Indented control-flow keywords strongly suggest leaked implementation logic.
INDENTED_CONTROL_FLOW_RE = re.compile(
    r"^[ \t]+(?:for|while|switch|if|elif|else|try|catch)\b(?:\s*[\(:{]|\s+\S)"
)

STUB_MARKER_RE = re.compile(
    r"(?:NotImplementedError|TODO|todo!\(|unimplemented!\(|panic\(|throw\s+new\s+Error)"
)

SUBGOAL_MARKER_RE = re.compile(r"\bSUBGOAL\s*:")

TEST_DECL_RE = re.compile(
    r"^\s*(?:"
    r"(?:async\s+)?def\s+test_\w+"
    r"|(?:it|test)\s*\("
    r"|func\s+Test(?!Main\s*\()[A-Z0-9_]\w*\s*\("
    r"|#\[(?:\w+::)*test\s*[(\]]"
    r")"
)

ANNOTATION_RE = re.compile(r"^\s*(?:@\w|#!?\[)")
BODY_OPEN_RE = re.compile(r"[{:]\s*(?:(?://|#).*)?$")

CLAIM_RE = re.compile(r"\bclaim\s*:\s*(.+)", re.IGNORECASE)
CLAIM_TRAILER = " \t*/\"'"

VAGUE_CLAIM_RE = re.compile(
    r"^(?:"
    r"(?:it\s+)?works?(?:\s+correctly|\s+properly|\s+as\s+expected)?"
    r"|should\s+work"
    r"|handles?\s+(?:it|this|errors?|cases?)"
    r"|returns?\s+(?:expected|correct|valid)(?:\s+result|\s+value)?"
    r"|passes?"
    r"|is\s+valid"
    r")\.?$",
    re.IGNORECASE,
)


def read_lines(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: Could not read {path}: {exc}", file=sys.stderr)
        sys.exit(2)


def classify(lines: list[str]) -> list[Kind]:
    """Return the kind of each line, tracking block comments and triple-quoted strings."""
    kinds: list[Kind] = []
    closer: str | None = None
    inside = Kind.PROSE
    opened_at = 0
    for idx, line in enumerate(lines):
        if closer is not None:
            kinds.append(inside)
            if closer in line:
                closer = None
        elif not line.strip():
            kinds.append(Kind.OTHER)
        elif BLOCK_COMMENT_OPEN_RE.match(line):
            kinds.append(Kind.PROSE)
            if "*/" not in line:
                closer, inside = "*/", Kind.PROSE
        elif LINE_COMMENT_RE.match(line):
            kinds.append(Kind.PROSE)
        else:
            is_docstring = bool(DOCSTRING_OPEN_RE.match(line))
            kinds.append(Kind.PROSE if is_docstring else Kind.CODE)
            quotes = TRIPLE_QUOTE_RE.findall(line)
            if quotes and quotes.count(quotes[0]) % 2:
                closer, opened_at = quotes[0], idx
                inside = Kind.PROSE if is_docstring else Kind.OTHER
    if closer is not None and closer != "*/":
        # A string that never closes cannot compile, so its opener was misread.
        kinds[opened_at + 1 :] = classify(lines[opened_at + 1 :])
    return kinds


def comment_text(line: str, kind: Kind) -> str:
    """Return the part of the line that is a comment or docstring."""
    if kind is Kind.PROSE:
        return line
    trailing = TRAILING_COMMENT_RE.search(line) if kind is Kind.CODE else None
    return trailing.group() if trailing else ""


def check_impl(path: Path) -> tuple[list[str], list[str]]:
    lines = read_lines(path)
    errors: list[str] = []
    warnings: list[str] = []

    has_stub = False
    has_subgoal = False

    for idx, (line, kind) in enumerate(zip(lines, classify(lines)), start=1):
        if STUB_MARKER_RE.search(line):
            has_stub = True
        if SUBGOAL_MARKER_RE.search(line):
            has_subgoal = True

        match = PSEUDOCODE_RE.search(comment_text(line, kind))
        if match:
            errors.append(
                f"{path}:{idx}: pseudocode phrasing in comment "
                f"({match.group(0)!r}); rewrite as an abstract SUBGOAL/INVARIANT"
            )

        stripped = line.strip()
        if kind is not Kind.CODE or stripped.startswith("if TYPE_CHECKING"):
            continue

        if INDENTED_CONTROL_FLOW_RE.match(line):
            errors.append(
                f"{path}:{idx}: indented control-flow statement detected "
                f"({stripped[:60]!r}); remove implementation code from scaffold"
            )

    if not has_stub:
        errors.append(
            f"{path}: no unimplemented stub marker found "
            "(expected NotImplementedError, TODO, todo!(), unimplemented!(), panic(), "
            "or throw new Error)"
        )
    if not has_subgoal:
        warnings.append(
            f"{path}: no SUBGOAL: marker found; label what each function body must achieve"
        )

    return errors, warnings


def owned_prose(
    lines: list[str], kinds: list[Kind], decl: int, next_decl: int, floor: int
) -> tuple[list[str], int]:
    """Return the comment lines that the test at `decl` owns, and the next floor.

    A test owns the comment block directly above it and its annotations, and
    the comment block that opens its body. The body opens on the last line of
    the unbroken run of code that starts at the declaration. `floor` is the
    first line that the previous test does not own, so no line belongs to two
    tests.
    """
    head = decl
    for idx in range(decl - 1, floor - 1, -1):
        if kinds[idx] is not Kind.CODE:
            break
        if ANNOTATION_RE.match(lines[idx]):
            head = idx

    above: list[str] = []
    for idx in range(head - 1, floor - 1, -1):
        if kinds[idx] is not Kind.PROSE:
            break
        above.append(lines[idx])

    body_top: list[str] = []
    end = decl + 1
    while end < next_decl and kinds[end] is Kind.CODE:
        end += 1
    if BODY_OPEN_RE.search(lines[end - 1]):
        while end < next_decl and kinds[end] is Kind.PROSE:
            body_top.append(lines[end])
            end += 1

    return above + body_top, end


def check_test(path: Path) -> tuple[list[str], list[str]]:
    lines = read_lines(path)
    kinds = classify(lines)
    errors: list[str] = []
    warnings: list[str] = []

    decls = [
        idx
        for idx, line in enumerate(lines)
        if kinds[idx] is Kind.CODE and TEST_DECL_RE.match(line)
    ]
    floor = 0
    for decl, next_decl in zip(decls, decls[1:] + [len(lines)]):
        prose, floor = owned_prose(lines, kinds, decl, next_decl, floor)
        claims = (CLAIM_RE.search(line) for line in prose)
        claim_text = next(
            (match.group(1).strip(CLAIM_TRAILER) for match in claims if match), None
        )

        line_no = decl + 1
        if claim_text is None:
            errors.append(
                f"{path}:{line_no}: test has no 'Claim:' comment; "
                "put one directly above the test or first in its body"
            )
        elif VAGUE_CLAIM_RE.match(claim_text) or len(claim_text.split()) < 4:
            errors.append(
                f"{path}:{line_no}: 'Claim:' is too vague ({claim_text!r}); "
                "state the specific condition and invariant"
            )

    if not decls:
        warnings.append(
            f"{path}: no recognized test declarations found "
            "(checked Python pytest, JS/TS it/test, Go func Test*, Rust #[test])"
        )

    return errors, warnings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Validate hand-coded scaffold files and claim-based test stubs."
    )
    parser.add_argument(
        "--mode",
        choices=("impl", "test"),
        required=True,
        help="Validation mode: 'impl' for source scaffolds, 'test' for test scaffolds.",
    )
    parser.add_argument("files", nargs="+", type=Path, help="Files to validate.")
    args = parser.parse_args(argv)

    all_errors: list[str] = []
    all_warnings: list[str] = []

    checker = check_impl if args.mode == "impl" else check_test
    for file_path in args.files:
        errs, warns = checker(file_path)
        all_errors.extend(errs)
        all_warnings.extend(warns)

    for warning in all_warnings:
        print(f"WARN:  {warning}")
    for error in all_errors:
        print(f"ERROR: {error}", file=sys.stderr)

    if all_errors:
        print(
            f"\nFAILED: {len(all_errors)} violation(s), {len(all_warnings)} warning(s).",
            file=sys.stderr,
        )
        return 1

    print(
        f"OK: {len(args.files)} file(s) passed --mode {args.mode} "
        f"({len(all_warnings)} warning(s))."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
