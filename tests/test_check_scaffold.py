"""Run scripts/check_scaffold.py as a user does and check its exit code.

Run from the repo root:
  python3 -m unittest discover -s tests
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check_scaffold.py"
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
SUBGOAL_EXAMPLES = (ROOT / "references" / "subgoal-examples.md").read_text(encoding="utf-8")
TEST_CLAIMS_GUIDE = (ROOT / "references" / "test-claims-guide.md").read_text(encoding="utf-8")

PASSED, VIOLATION, UNREADABLE = 0, 1, 2
SUFFIX = {"ts": ".ts", "python": ".py"}
FENCE_OPEN_RE = re.compile(r"^```(\w+)$")
CLAIM_ROW_RE = re.compile(r"^\| \*\*(Weak|Strong) \(\w+\)\*\* \| `(Claim: [^`]+)`")


def fenced_blocks(markdown: str) -> list[tuple[str, str, str]]:
    """Return (nearest heading, language, body) for each fenced code block."""
    blocks = []
    heading = ""
    language = None
    body: list[str] = []
    for line in markdown.splitlines():
        if language is None:
            if line.startswith("#"):
                heading = line.lstrip("#").strip()
            opened = FENCE_OPEN_RE.match(line)
            if opened:
                language, body = opened.group(1), []
        elif line == "```":
            blocks.append((heading, language, "\n".join(body) + "\n"))
            language = None
        else:
            body.append(line)
    return blocks


class ValidatorTestCase(unittest.TestCase):
    def setUp(self) -> None:
        workdir = tempfile.TemporaryDirectory()
        self.addCleanup(workdir.cleanup)
        self.workdir = Path(workdir.name)

    def run_validator(self, mode: str, path: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--mode", mode, str(path)],
            capture_output=True,
            text=True,
        )

    def assert_exit(self, expected: int, mode: str, filename: str, text: str) -> str:
        path = self.workdir / filename
        path.write_text(text, encoding="utf-8")
        result = self.run_validator(mode, path)
        output = result.stdout + result.stderr
        self.assertEqual(expected, result.returncode, output)
        return output


class DocumentedExamplesTest(ValidatorTestCase):
    def test_subgoal_examples_get_the_verdict_of_their_heading(self) -> None:
        blocks = [block for block in fenced_blocks(SUBGOAL_EXAMPLES) if block[1] in SUFFIX]
        verdicts = {"Bad": VIOLATION, "Good": PASSED}
        self.assertEqual(set(verdicts), {heading.split()[0].rstrip(":") for heading, _, _ in blocks})
        for heading, language, body in blocks:
            with self.subTest(heading=heading, language=language):
                expected = verdicts[heading.split()[0].rstrip(":")]
                self.assert_exit(expected, "impl", f"example{SUFFIX[language]}", body)

    def test_assertion_stub_example_passes(self) -> None:
        examples = [body for _, language, body in fenced_blocks(TEST_CLAIMS_GUIDE) if language == "ts"]
        self.assertEqual(1, len(examples))
        self.assert_exit(PASSED, "test", "example.test.ts", examples[0])

    def test_claim_table_rows_get_the_verdict_of_their_quality(self) -> None:
        rows = [row.groups() for row in map(CLAIM_ROW_RE.match, TEST_CLAIMS_GUIDE.splitlines()) if row]
        verdicts = {"Weak": VIOLATION, "Strong": PASSED}
        self.assertEqual(set(verdicts), {quality for quality, _ in rows})
        for quality, claim in rows:
            with self.subTest(claim=claim):
                self.assert_exit(verdicts[quality], "test", "row.test.ts", f"// {claim}\nit('x', () => {{}});\n")

    def test_gotcha_pseudocode_comment_is_a_violation(self) -> None:
        comment = "// Create a map, loop over records, if key exists merge values"
        self.assertIn(comment, SKILL)
        self.assert_exit(VIOLATION, "impl", "gotcha.ts", f'function f() {{\n  {comment}\n  throw new Error("TODO");\n}}\n')

    def test_gotcha_vague_claim_is_a_violation(self) -> None:
        comment = "// Claim: works properly"
        self.assertIn(comment, SKILL)
        self.assert_exit(VIOLATION, "test", "gotcha.test.ts", f"{comment}\nit('x', () => {{}});\n")


class ImplModeTest(ValidatorTestCase):
    def test_wrapped_docstring_line_is_not_control_flow(self) -> None:
        scaffold = dedent(
            '''\
            """
            Responsibility: Merge immutable WAL segments into a bounded snapshot
              for downstream readers.
            """


            def compact_wal(segments):
                # SUBGOAL: Publish the compacted segment atomically.
                raise NotImplementedError
            '''
        )
        self.assert_exit(PASSED, "impl", "header.py", scaffold)

    def test_wrapped_block_comment_line_is_not_control_flow(self) -> None:
        scaffold = dedent(
            """\
            /*
              Responsibility: Coordinate stock holds
                for incoming orders.
            */
            export function reserve(): void {
              // SUBGOAL: Validate request boundaries.
              throw new Error("TODO");
            }
            """
        )
        self.assert_exit(PASSED, "impl", "header.ts", scaffold)

    def test_pseudocode_in_docstring_is_a_violation(self) -> None:
        scaffold = dedent(
            '''\
            def compact_wal(segments):
                """Create an empty dict, then loop over the segments in order."""
                # SUBGOAL: Publish the compacted segment atomically.
                raise NotImplementedError
            '''
        )
        self.assert_exit(VIOLATION, "impl", "docstring.py", scaffold)

    def test_control_flow_after_docstring_is_a_violation(self) -> None:
        scaffold = dedent(
            '''\
            """
            Responsibility: Merge immutable WAL segments.
            """


            def compact_wal(segments):
                # SUBGOAL: Publish the compacted segment atomically.
                for segment in segments:
                    raise NotImplementedError
            '''
        )
        output = self.assert_exit(VIOLATION, "impl", "leak.py", scaffold)
        self.assertIn("leak.py:8:", output)

    def test_control_flow_after_string_literal_is_a_violation(self) -> None:
        scaffold = dedent(
            '''\
            QUERY = """
                select id from holds
                for update
            """


            def lock_holds(rows):
                # SUBGOAL: Lock the holds that belong to one order.
                for row in rows:
                    raise NotImplementedError
            '''
        )
        output = self.assert_exit(VIOLATION, "impl", "literal.py", scaffold)
        self.assertIn("literal.py:9:", output)
        self.assertNotIn("literal.py:3:", output)


class FileAccessTest(ValidatorTestCase):
    def test_missing_file_is_unreadable(self) -> None:
        result = self.run_validator("impl", self.workdir / "missing.ts")
        self.assertEqual(UNREADABLE, result.returncode, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
