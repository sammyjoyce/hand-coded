# hand-coded-scaffold

An [Agent Skill](https://agentskills.io/specification) that keeps your coding agent in planning, contract scaffolding, and conceptual review. You write and debug the implementation yourself.

## Install the skill

Clone this repo into a skills folder that your client scans. Keep the folder name `hand-coded-scaffold`, because the specification requires the folder name to match the skill `name`.

| Scope | Path |
| --- | --- |
| One project | `.agents/skills/hand-coded-scaffold/` |
| All projects | `~/.agents/skills/hand-coded-scaffold/` |
| Clients that scan `.claude/skills/` | `.claude/skills/hand-coded-scaffold/` |

## Validate the skill

From the parent folder, run the reference validator:

```bash
skills-ref validate ./hand-coded-scaffold
```

The `skills-ref` 0.1.1 release on PyPI installs the command as `agentskills`. To run that release without an install:

```bash
uvx --from skills-ref agentskills validate ./hand-coded-scaffold
```

## Layout

```text
hand-coded-scaffold/
├── SKILL.md
├── README.md
├── references/
│   ├── subgoal-examples.md
│   └── test-claims-guide.md
└── scripts/
    └── check_scaffold.py
```
