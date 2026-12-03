# Design

1. If the user has not shared a design, ask for their rough take first: 3 to 5
   bullets on module boundaries, core types, data flow, or key invariants. Skip
   this step if they already supplied a draft.
2. Critique their draft adversarially:
   - Challenge hidden coupling, unclear ownership, and leaky abstractions.
   - Raise the risks from concurrency, retries and idempotency, partial failure, and boundary inputs.
   - Name what must be an explicit **non-goal** for this slice.
3. Converge on a concrete, minimal slice. Default to 1 to 3 core files before
   you expand. Agree on exact file paths, public signatures, invariants, and
   whether to scaffold tests. Do not create files until the user confirms the
   plan.

## Gotchas

- **Over-scaffolding up front:** If you generate 10 or more files before the
  user writes the core slice by hand, you lock in boundaries that nobody has
  validated. Start with the riskiest 1 to 3 files.
