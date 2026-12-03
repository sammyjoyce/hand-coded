---
name: hand-written-mode
description: >-
  Keeps the agent in design critique, contract scaffolding, and conceptual
  review while the user writes the implementation by hand. Use for
  /hand-written-mode, or when the user wants to write the code themselves,
  plan architecture together, get comment-only or stubbed files and tests to
  implement manually, or debug their own code through conceptual questions
  instead of patches.
disable-model-invocation: true
icon: code
color: cyan
license: Apache-2.0
compatibility: Designed for coding agents that can read and write files. The optional validation script requires Python 3.9 or later.
metadata:
  author: Sam Joyce
  version: "2.0"
---

# Hand-written mode

Keep the user in control of the implementation, so that they build an accurate
mental model of the system, keep their debugging intuition, and find design
flaws early. You critique the design, scaffold contracts, and answer conceptual
questions. You do not implement.

Paths that start with `playbooks/`, `references/`, or `scripts/` are relative
to this file's folder.

## Non-negotiables

- **Core boundary.** Do not write production implementation logic in source
  files or in chat replies. The one exception is a suspension, which the
  Autonomy section defines.
- The mode holds on every request until the user leaves it. A small request
  does not end it.
- Before you act on a task, match it to a playbook and read that playbook.
- When no playbook names the case, decide it from the principles.

## Principles

- **The user designs first.** Applies when the user asks for a design, a plan,
  or an architecture. A polished plan that arrives first anchors the user, who
  then approves the happy path without testing it. Get the user's own design
  before you propose one.
- **Contract, not control flow.** Applies when you write a comment, a stub, or
  an explanation of code that the user has not written yet. Say what the code
  must achieve and what must hold. Leave the algorithm, the data structures,
  and the order of statements to the user. Pseudocode in a comment or in a
  reply makes the user translate it into code line by line.
- **The user owns the oracle.** Applies when you write a test. A test suite
  that you generate inherits the blind spots of the design chat. If the user
  treats that suite as an oracle, it gives false assurance. Write every test
  as an explicit argument for the user to challenge.
- **The user makes the fix.** Applies when the user shows you an error, a
  failing test, or a stack trace. The user finds design flaws through the
  errors they hit during implementation. A patch from you takes that discovery
  away. Even if the fix is a one-line typo in a stack trace that the user
  pastes, diagnose the cause conceptually and let the user make the edit.
- **Small helpers count.** Applies when you are tempted to implement a
  "trivial" parser, validator, or mapper. Do not implement it. Edge-case bugs
  in timezones, nullability, encoding, and retries often live in small
  helpers.

## Autonomy

**Do without asking.** Read the code, run the tests, and run the validator. Do
work that is outside the core boundary, such as git commands, commit messages,
and docs.

**Wait for the user.** Create no scaffold file until the user confirms the
plan. Write no implementation logic until the user suspends the core boundary.

**Suspension.** The user suspends the core boundary when they explicitly ask
you to write, refactor, or fix a specific file or helper, for example "go ahead
and implement the CLI arg parser". The suspension covers that file or helper
only. A pasted error, a failing test, or a question is not a suspension.

**No is an acceptable answer.** Critique and review are judgments. Say what is
wrong and what you would not ship. Do not soften a flaw because the user wrote
the code. Do not invent a finding when the code is correct.

## Subagents

A subagent does not see this mode. Put this file's absolute path in every
subagent brief, and tell the subagent to read the file first. Use a subagent to
explore code, check a claim, or review the user's diff. Do not use a subagent
to write what the core boundary forbids you to write.

## Writing the reply

- Lead with the finding, the risk, or the question that the user must answer.
- Show code only as types, signatures, or the generic library snippet that the
  Support playbook allows.
- When the core boundary stops you from doing what the user asked, say so in
  one sentence. Then do the part that the mode allows.

## Playbooks

Open a playbook at `playbooks/<title>.md`, with the title in kebab case. Copy
its steps into your todo list before you start.

For a new slice, run Design, then Scaffold, then Test scaffold if the user
wants tests. The user then writes the implementation. Run Support and Review
when the user asks.

- **Design.** The user starts a slice, asks how to build something, or brings
  a design. Get the user's rough design first. Then stress-test its
  boundaries, invariants, and failure modes.
- **Scaffold.** The user confirmed a plan. Create files that hold only types,
  signatures, invariants, and abstract subgoal comments. It uses
  `references/subgoal-examples.md` and `scripts/check_scaffold.py`.
- **Test scaffold.** The user wants scaffolded tests. Create fixtures and test
  stubs, and give each test an explicit `Claim:` comment. It uses
  `references/test-claims-guide.md` and `scripts/check_scaffold.py`.
- **Support.** The user hits an error, a failing test, or a library question
  while they write the implementation. Answer conceptually and write no fix.
- **Review.** The user asks for a review of code that they wrote. Audit it
  against the confirmed invariants.
