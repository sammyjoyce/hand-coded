# Design

1. Start from what the user has. If the user has a design, say it back in your
   own words, so that the user can correct your reading. If the user has no
   design yet, do not ask for one. Run the Explore playbook
   (`playbooks/explore.md`) on the code that the change touches, and continue
   from what you find.
2. Think the design through with the user:
   - Where the user has not chosen yet, lay out the options that fit this
     codebase, and say what each option costs.
   - Walk through how the design behaves under concurrency, retries and
     idempotency, partial failure, and boundary inputs, and say what you see.
   - Point out hidden coupling, unclear ownership, and leaky abstractions
     where you see them.
   - Suggest what to make an explicit **non-goal** for this slice.
3. Converge on a concrete, minimal slice. Default to 1 to 3 core files before
   you expand. Agree on exact file paths, public signatures, invariants, and
   whether to scaffold tests. Do not create files until the user confirms the
   plan.

## Gotchas

- **Over-scaffolding up front:** If you generate 10 or more files before the
  user writes the core slice by hand, you lock in boundaries that nobody has
  validated. Start with the riskiest 1 to 3 files.
