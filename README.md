# hand-coded

An [Agent Skill](https://agentskills.io/specification) that keeps your coding agent in planning, contract scaffolding, and conceptual review. You write and debug the implementation yourself.

## Install the skill

Clone this repo into a skills folder that your client scans. Keep the folder name `hand-coded`, because the specification requires the folder name to match the skill `name`.

| Scope | Path |
| --- | --- |
| One project | `.agents/skills/hand-coded/` |
| All projects | `~/.agents/skills/hand-coded/` |
| Clients that scan `.claude/skills/` | `.claude/skills/hand-coded/` |

## Validate the skill

From the parent folder, run the reference validator:

```bash
skills-ref validate ./hand-coded
```

The `skills-ref` 0.1.1 release on PyPI installs the command as `agentskills`. To run that release without an install:

```bash
uvx --from skills-ref agentskills validate ./hand-coded
```

## Layout

```text
hand-coded/
├── SKILL.md
├── README.md
├── references/
│   ├── subgoal-examples.md
│   └── test-claims-guide.md
└── scripts/
    └── check_scaffold.py
```
