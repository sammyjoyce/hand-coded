# Claim-Based Test Scaffolding Reference

Tests generated directly from a planning chat often codify the exact blind spots
agreed on during planning. Requiring an explicit `Claim:` on every test turns
the test file into a falsifiable design review artifact.

## Anatomy of a Valid Claim

Every test must carry a `Claim:` comment immediately above or at the top of the
test body following the pattern:

```text
Claim: Under <specific condition/input>, <invariant holds or failure mode is prevented>.
```

| Quality | Example | Why |
| --- | --- | --- |
| **Weak (Reject)** | `Claim: reserveInventory works correctly` | Restates function name; untestable as a design argument. |
| **Weak (Reject)** | `Claim: handles errors` | Hides which error and what state invariant must survive. |
| **Strong (Accept)** | `Claim: two concurrent retries with the same idempotencyKey produce one reservation and invoke ledger.recordHold at most once` | Names concurrency trigger + observable invariant. |
| **Strong (Accept)** | `Claim: a ledger RPC timeout leaves no stock permanently locked and marks the hold recoverable` | Names failure mode + recovery invariant. |

## Default Mode: Assertion Stubs

Unless the user explicitly requests full assertions, build the fixtures and
arrange/act scaffolding, then leave assertions as TODOs so the engineer actively
verifies the expected contract.

```ts
describe("reserveInventory", () => {
  // Shared fixture helpers live here so setup friction stays low.

  // Claim: concurrent retries with the same idempotencyKey execute a single
  // stock decrement and return identical reservation IDs.
  it("deduplicates concurrent retries by idempotency key", async () => {
    const { db, ledger, req } = makeReservationFixture({ stock: 5, qty: 2 });

    const [first, second] = await Promise.all([
      reserveInventory(req, db, ledger),
      reserveInventory(req, db, ledger),
    ]);

    // TODO(assert): Verify first.id === second.id, remaining stock is 3,
    // and ledger.recordHold was called once (or decide whether duplicate
    // ledger calls must be idempotent downstream).
    throw new Error("TODO: write assertions");
  });

  // Claim: if any line item lacks stock, no partial holds persist for earlier items.
  it("rolls back all items when one item is out of stock", async () => {
    const { db, ledger, req } = makeMultiItemFixture({
      skuA: { stock: 5, qty: 2 },
      skuB: { stock: 1, qty: 3 },
    });

    // TODO(assert): Verify rejection error type and confirm skuA stock remains 5
    // and ledger.recordHold was never invoked.
    throw new Error("TODO: write assertions");
  });
});
```

## Full-Assertion Mode (Only When Explicitly Requested)

If the user asks for working assertions up front:

1. Still attach a `Claim:` to every test.
2. Add an `Assumptions to challenge` block at the top of the file calling out
   2–4 assumptions baked into the tests (e.g., clock source, error taxonomy,
   isolation level, mock fidelity) so the engineer audits the oracle before
   trusting a green run.
