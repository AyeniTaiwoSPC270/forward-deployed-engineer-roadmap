# Contracts: the tests that stop the integration breaking

> Unit tests pass, the service is green, and the integration still fails because the other team renamed a field. Contract tests check the promise between two systems, not the internals of either.

## The gap contracts fill

Three testing layers, three blind spots.

**Unit tests** check a function against its own expectations. They cannot see that the caller sends a different shape.

**End-to-end tests** check the whole path, but they are slow, flaky, and they need every service running. They fail late, and they fail for many reasons at once.

**Contract tests** check that the consumer's expectations and the provider's responses agree. They run fast, they localise the failure to a pair of services, and they can run without deploying either side.

## Consumer-driven contracts

The consumer writes down what it needs — the requests it sends and the fields it reads — and publishes that as a contract. The provider verifies its own responses against every published contract.

```json
{
  "consumer": "reporting-service",
  "provider": "orders-api",
  "interactions": [
    {
      "description": "get a single order",
      "request": { "method": "GET", "path": "/orders/42" },
      "response": {
        "status": 200,
        "body": { "id": 42, "total": 1999, "currency": "GBP" }
      }
    }
  ]
}
```

The key property: **the provider is checked against real consumer needs, not against its own idea of correct.** A provider that adds a field is fine; a provider that removes one a consumer reads fails the build before deployment.

## What to assert, and what to leave alone

A contract should specify the minimum the consumer depends on, and nothing more.

**Assert** the fields read, their types, the status codes for the cases the consumer handles, and the error shape.

**Do not assert** fields the consumer ignores, exact ordering unless it matters, or extra fields — the provider must be free to add.

This asymmetry is the point. Strict equality contracts turn every additive change into a breaking change, and teams respond by disabling the tests.

```python
def assert_subset(actual, expected, path=""):
    """Every key in expected must exist in actual with a matching type."""
    for key, want in expected.items():
        assert key in actual, f"missing {path}{key}"
        got = actual[key]
        if isinstance(want, dict):
            assert isinstance(got, dict), f"{path}{key} is not an object"
            assert_subset(got, want, path + key + ".")
        else:
            assert type(got) is type(want), f"{path}{key}: {type(got)} != {type(want)}"
```

## Provider verification in CI

The provider runs the contract suite against its own build, using its own test data, and fails the pipeline on a mismatch.

```bash
# pseudo-CI
pytest tests/contract --provider-state=order-42-exists
pytest tests/contract --provider-state=order-42-missing
```

The states matter: a contract that only covers the happy path misses the error shape, and the error shape is where integrations usually break.

For HTTP, a mock server replays the contract on the consumer side so the consumer's tests do not need the provider running. For messages, the same idea applies to the event schema: the producer verifies against the consumers' declared fields.

## Versioning and evolution

Contracts make the compatibility rules explicit. Three changes and their status.

**Adding an optional field**: safe. Consumers ignore it.

**Adding a required field**: breaking, unless it has a default.

**Renaming or removing a field**: breaking. Deprecate, dual-write, migrate consumers, then remove.

**Changing a type**: breaking, even when it looks compatible. `"1999"` versus `1999` breaks parsers.

**Changing semantics**: the most dangerous, and invisible to type checks. A field that used to be in cents and is now in pounds passes every schema test.

The last one is why contracts include example values, not just types, and why a change review must ask "does this mean the same thing?" rather than "does this parse?".

## Contracts beyond HTTP

**Event schemas.** Producers and consumers of a queue are a provider/consumer pair with no request to inspect. Use a schema registry, and verify that each consumer can read the current and previous versions.

**Database schemas.** A migration is a contract with every query. Test that the previous version's queries still work after the migration — a shadow read or a replay of recorded queries.

**Files and exports.** A CSV or Parquet export is a contract with whoever consumes it. Column names, types and units are the interface.

**Function boundaries inside a monolith.** A module's public functions are contracts too; the same subset-assertion idea applies to the return shape.

## The failure mode to avoid

Contract tests that assert the provider's entire response become a snapshot test of the provider. Every legitimate change breaks them, teams update the contract reflexively without reading it, and the suite becomes a rubber stamp.

The discipline is the same as any other test: a contract asserts what the consumer *needs*, with a comment saying why. If nobody can name the consumer, the contract should not exist.

## A practical rollout

1. Pick the integration that broke most recently.
2. Write down what the consumer reads — from its code, not from documentation.
3. Create the contract with those fields and the error cases.
4. Add provider verification to CI.
5. Add consumer-side replay so the consumer's tests run without the provider.
6. Repeat for the next most painful pair; do not attempt a big-bang rollout.

Six integrations covered this way prevent most of the "it worked in staging" incidents, and the work is a day per pair.

:::practice "Contract one integration"
1. Choose a client and a service in a codebase you have. List the fields the client reads.
2. Write a contract with those fields only, plus one error case.
3. Implement a subset assertion and run it against a recorded response.
4. Change a field name in the response and confirm the contract fails with a useful message.
5. Add a field to the response and confirm the contract still passes.
6. Write the compatibility rule for a required-field addition in the README.
:::

:::resources
WATCH | Contracts: the tests that stop the integration breaking — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+contracts+tests+stop+integration+breaking | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Contracts assert only the fields consumers actually read.
- Provider verification runs in CI against current and previous consumer contracts.
- Breaking changes are classified before merge, not discovered at deploy.
:::
