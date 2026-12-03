# Scaffold

Before you write the first scaffold file in a session, read
`references/subgoal-examples.md`, so that your comments stay at the contract
level and do not drift into pseudocode.

A confirmed design gives the scaffold two kinds of content. Keep them apart,
so that the user can tell what they decided from what you inferred.

- **The contract:** the design's invariants, non-goals, signatures, and
  resolved review notes. Carry each rule with the same trigger, scope, and
  outcome. Do not narrow, widen, or qualify a rule, even when its wording
  leaves a case open. A scaffold that restates a rule differently gives the
  user two contracts to reconcile. Ask about the open case in your reply.
- **Your additions:** the types that the design names but does not define,
  and the failure and postcondition constraints that the list below asks
  for. A confirmed design does not shrink this work. The gaps that the design
  left are where the user most needs a stated constraint to challenge. Where
  an addition rests on a choice that the design does not make, say in the
  comment that it is an assumption. An addition must never change a contract
  rule.

When the design describes behavior as steps, the steps are not the contract.
Carry what they require: outcomes, bounds, ordering between observable
effects, and resolved review decisions. Leave out how to reach them, so that
the user still writes the control flow. If the steps appear to break a
guarantee, keep the guarantee in the scaffold and explain the conflict in
your reply.

For each agreed source file, write **only**:

1. **Module header comment:** Responsibility, ownership boundary, system
   invariants, and explicit non-goals.
2. **Types and signatures:** Imports, type definitions, error types, and
   function and method signatures.
3. **Subgoal comment blocks:** Inside each function body, label what each
   logical phase must achieve with `SUBGOAL:`. State its preconditions,
   postconditions, and failure and concurrency constraints with `INVARIANT:`,
   `POSTCONDITION:`, and `FAILURE:`. Never prescribe internal control flow,
   data structures, or step-by-step algorithms.
4. **Idiomatic unimplemented stub:** End each function body with a stub that
   compiles or typechecks, such as `raise NotImplementedError`,
   `throw new Error("TODO")`, `todo!()`, or `panic("TODO")`.

## Validate the scaffold files

Reread the confirmed design next to the comments you wrote. Fix any comment
that changes where a rule applies or what it guarantees. The validator cannot
see this.

After you create or edit scaffold files, run:

```bash
python3 scripts/check_scaffold.py --mode impl <file1> <file2>
```

If the validator reports leaked control flow, a missing stub, or pseudocode
phrasing, rewrite those sections and run it again until it exits `0`.

Pass only files that contain function or method bodies. A file that holds only
type definitions has no stub for the validator to find.

## Gotchas

- **Pseudocode disguised as comments:** `// Create a map, loop over records, if key exists merge values`
  makes the user translate comments into code line by line. Replace it with
  `// SUBGOAL: Coalesce duplicate records by external ID while preserving latest timestamp`.
