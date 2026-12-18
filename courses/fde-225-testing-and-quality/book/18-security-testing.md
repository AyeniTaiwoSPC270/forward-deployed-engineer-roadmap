# Testing the things an attacker will try

> Security tests are ordinary tests with an adversarial input list. You already know how to assert; what you need is a catalogue of the inputs that matter and a habit of running them.

## The four layers

**Dependencies**: known vulnerabilities in packages.

**Static analysis**: patterns in your code — secrets, unsafe deserialisation, SQL built by concatenation.

**Dynamic testing**: exercising the running system with hostile input.

**Authorisation tests**: the layer most often missing, and the one that causes most real breaches.

Each is cheap to add and catches a different class. None is sufficient.

## Dependencies and secrets

```bash
pip-audit                       # python
npm audit --audit-level=high    # node
trivy fs --scanners vuln,secret .
```

Run in CI, fail on high severity with a known fix, and keep a dated allow-list for the rest. An audit that fails on 400 transitive advisories with no fix gets disabled within a week; a curated one survives.

Secrets scanning is the highest-value static check, because a committed key is a real incident, not a hypothetical. Scan the diff, not just the tree, and enable push protection in the repository settings.

## Injection, and the tests that catch it

The classic four, each with a test that should be in every suite touching a boundary.

**SQL injection.** Input `' OR '1'='1` and `'; DROP TABLE users; --`. The test asserts a parameterised query returns zero rows or an error, never all rows.

**Command injection.** Input `; rm -rf /` and `$(whoami)` into anything passed to a shell. The test asserts no shell is involved or the characters are rejected.

**Path traversal.** Input `../../etc/passwd` and encoded variants `%2e%2e%2f`. The test asserts a 400 or a 404, never the file.

**Template injection.** Input `{{7*7}}` and `${7*7}`. The test asserts the literal string is rendered, not `49`.

```python
@pytest.mark.parametrize("payload", [
    "' OR '1'='1",
    "'; DROP TABLE users; --",
    "1; SELECT pg_sleep(5)",
    "%27%20OR%201=1",
])
def test_search_is_not_injectable(client, payload):
    r = client.get("/search", params={"q": payload})
    assert r.status_code in (200, 400)
    assert len(r.json()["results"]) == 0
```

## Authorisation: the missing layer

Authentication tests ask "can I log in?" Authorisation tests ask "can this user do this?" The second is where breaches happen, and it is usually untested.

The pattern: for every endpoint and every role, a matrix of allowed and denied.

```python
@pytest.mark.parametrize("role,expected", [
    ("admin", 200),
    ("member", 403),
    ("other_tenant_member", 404),   # do not leak existence
    ("anonymous", 401),
])
def test_get_invoice(client, make_user, invoice, role, expected):
    user = make_user(role=role)
    r = client.get(f"/invoices/{invoice.id}", headers=auth(user))
    assert r.status_code == expected
```

Four cases every protected resource needs:

**Horizontal**: a user in the same role but another tenant. Must fail. This is the IDOR bug, and it is the most common serious vulnerability in business applications.

**Vertical**: a lower-privileged user attempting an admin action. Must fail.

**Object-level**: a valid ID belonging to someone else. Must 404, not 403, unless existence is public.

**Mass assignment**: sending `role: "admin"` in a profile update. Must be ignored.

The last one is a one-line test that catches a whole class of framework-level mistakes.

## Input handling beyond injection

**Size limits.** Send a 100 MB body; assert a 413 before the server buffers it. Send a deeply nested JSON; assert a parse error rather than a stack overflow.

**Type confusion.** Send `{"id": {"$ne": null}}` to a Mongo query, `"id": true` to an integer field, an array where a scalar is expected. Assert validation rejects it.

**Unicode and encoding.** Send `%00`, invalid UTF-8, right-to-left override characters, and a 10,000-character name. Assert storage and display do not break.

**File uploads.** Send a `.php` with an image content type, a zip bomb, and a filename with `../`. Assert the server validates content, not just the extension, and stores outside the web root.

## Rate limiting and abuse

Tests for the controls that make an incident survivable.

**Login attempts**: 20 wrong passwords for one account; assert throttling and a generic error that does not reveal whether the account exists.

**Enumeration**: request password reset for a known and an unknown email; assert identical responses and timing.

**Expensive endpoints**: hammer a search endpoint; assert a 429 with a `Retry-After`.

**Token lifetime**: assert an expired token is rejected, a token from another user is rejected, and a revoked session stops working immediately.

## What not to hand-roll

Do not write your own cryptography, your own session handling, or your own OAuth flow to "keep it simple". Use a library and test the integration, not the primitives. The tests in this chapter verify that you used the library correctly, not that you reimplemented it well.

Similarly, a passing scan is not a security assessment. The tests here catch known patterns; a determined attacker uses the pattern you have not thought of. For anything handling payments, health data or authentication, get a professional review.

## A minimal, honest programme

For a small team, in order of value per hour:

1. Secret scanning in CI with push protection.
2. Dependency audit with a curated allow-list.
3. The authorisation matrix for every protected endpoint.
4. The four injection payloads on every input.
5. Login throttling and generic errors.
6. A quarterly external scan or review.

That list is a week of work and covers the vulnerabilities that actually appear in incident reports. Everything beyond it is specialisation.

:::practice "Attack your own app"
1. Run a secret scan and a dependency audit. Fix what is fixable; record the rest with a date.
2. Write the authorisation matrix for one resource and run all four cases.
3. Send each injection payload to every text input you have.
4. Try mass assignment on the user update endpoint.
5. Send an oversized body and a deeply nested JSON.
6. Attempt 20 logins and verify the throttle, then check the error messages for enumeration.
:::

:::resources
WATCH | Testing the things an attacker will try — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+testing+things+attacker+will+try | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Secrets and dependency vulnerabilities are scanned on every push.
- Every protected resource has horizontal, vertical and object-level authorisation tests.
- Injection payloads are part of the input test suite, not a one-off audit.
:::
