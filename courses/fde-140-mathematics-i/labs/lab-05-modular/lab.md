# Lab 5 — Modular arithmetic, from Euclid to a toy RSA

**5 hours · 33 hidden tests · pass 70**

## Goal

Build `modular.py`: modular exponentiation, modular inverse, gcd and lcm with Bézout coefficients, the Chinese Remainder Theorem, and a complete toy RSA round trip. The RSA operation is not a demonstration — it generates the key, encrypts, decrypts, and reports whether the round trip was valid.

## Required interface

```
python modular.py <op> <input.json>
```

| `op` | Input | Output |
|---|---|---|
| `pow` | `{"base":65,"exponent":17,"modulus":3233}` | `{"value":…,"base":base%m,"exponent":…,"modulus":…}` |
| `inverse` | `{"a":17,"m":101}` | `{"value":x}` with `a·x ≡ 1 (mod m)` |
| `gcd` | `{"a":36,"b":60}` | `{"gcd":…,"lcm":…,"bezout":[x,y]}` |
| `egcd` | `{"a":240,"b":46}` | `{"gcd":…,"x":…,"y":…,"check":a·x+b·y}` |
| `crt` | `{"congruences":[[2,3],[3,5],[2,7]]}` | `{"solution":…,"modulus":…}` |
| `rsa` | `{"p":61,"q":53,"e":17,"message":65}` | `{"n":…,"phi":…,"d":…,"ciphertext":…,"decrypted":…,"valid":bool}` |

All values are integers. `pow` requires `exponent >= 0` and `modulus >= 1`; `inverse` requires `m >= 2`; CRT moduli must be `>= 1` and remainders are normalised into `[0, m)`.

`egcd` must return coefficients satisfying the identity, and `check` must equal `gcd` — this is not decoration, it is the assertion that catches a wrong implementation of the back-substitution.

`rsa` requires distinct primes `p`, `q`, `gcd(e, φ(n)) = 1`, and `0 <= message < n`. Compute `d = e⁻¹ mod φ(n)` and report all five values.

## Rules

- Standard library only. `pow(base, exp, mod)` and `pow(e, -1, phi)` are allowed — this lab is about understanding the algorithms, not reimplementing `pow` badly.
- Exit codes: `0` ok, `64` usage, `65` bad input, `70` unknown op, **`71`** no inverse / inconsistent congruences.
- `gcd` of `(0,0)` is 0 and its `lcm` is 0; `gcd` of negative values is positive.
- `crt` must handle **non-coprime** moduli: `x ≡ 1 (mod 4)` and `x ≡ 3 (mod 6)` has the solution 7 (mod 12); `x ≡ 1 (mod 4)` with `x ≡ 2 (mod 6)` has none.
- stdout carries one JSON object; errors go to stderr.

## Errors

| Condition | Exit |
|---|---|
| missing args | 64 |
| non-integer, negative exponent, modulus < 1, `m < 2` for inverse, bad congruence shape, non-prime or equal p/q, `gcd(e,φ) ≠ 1`, message out of range | 65 |
| unknown `op` | 70 |
| no inverse exists, CRT system inconsistent | 71 |

## Acceptance criteria

1. `pow` handles exponent 10¹⁸ without building the power, and normalises a negative base into `[0, m)`.
2. `inverse` returns a value that multiplies back to 1, or exits 71 when `gcd(a, m) ≠ 1`.
3. `egcd` returns coefficients whose check equals the gcd, including for negative and zero inputs.
4. CRT solves the three-congruence textbook system (23 mod 105), the consistent non-coprime system, and refuses the inconsistent one with `inconsistent` in the message.
5. RSA on `(61, 53, 17, 65)` yields `n = 3233`, `φ = 3120`, `d = 2753`, ciphertext 2790, decrypted 65, `valid: true`.
6. Every exit code exact; empty stdout on failure.

## How it is marked

| Criterion | Marks |
|---|---|
| modular exponentiation (6 tests) | 20 |
| inverse, including the impossible case (5 tests) | 20 |
| gcd, lcm, egcd identity (6 tests) | 15 |
| CRT, including non-coprime and inconsistent systems (5 tests) | 20 |
| RSA round trip and its input validation (7 tests) | 20 |
| unknown op, usage, non-integers (4 tests) | 5 |

## Hint ladder

1. **Use three-argument `pow`.** `pow(2, 10**18, p)` is instant; `2 ** 10**18` is a memory error. The lab's point is knowing why, not rewriting it.
2. **Inverse.** Either `pow(a, -1, m)` or extended Euclid, then `x % m`. Catch the `ValueError` from `pow` and turn it into exit 71 — a traceback is not a refusal.
3. **Extended Euclid.** Iterate `old_r, r = r, old_r - q*r` and the same for the coefficient pairs; work on absolute values and apply the signs at the end. Do not attempt a recursive version with sign juggling unless you test negatives.
4. **CRT.** Combine one congruence at a time: given `x ≡ r (mod M)` and `a ≡ b (mod m)`, let `g = gcd(M, m)`; if `(b − r) % g != 0` there is no solution; otherwise step `t = ((b − r)/g · M⁻¹ mod m/g)` and set `x = r + M·t`, `M = lcm(M, m)`.
5. **RSA.** `d = pow(e, -1, phi)`; ciphertext `pow(m, e, n)`; decrypted `pow(c, d, n)`; `valid = decrypted == message`. Validate the primes with a simple trial division — 61 and 53 are small, and the tests include a non-prime.
6. **`gcd` op.** `math.lcm(0, 9)` is 0 in Python 3.9+, but `math.lcm(0, 0)` is also 0. Guard it if you compute manually.

## Fixtures

```
fixtures/rsa_pow.json  {"base":65,"exponent":17,"modulus":3233}
fixtures/inverse.json  {"a":17,"m":101}
fixtures/gcd.json      {"a":36,"b":60}
fixtures/egcd.json     {"a":240,"b":46}     gcd 2
fixtures/crt.json      [[2,3],[3,5],[2,7]]
fixtures/rsa.json      {"p":61,"q":53,"e":17,"message":65}
```

## Professional detail

The exit-71 cases are the professional content. "No inverse exists" and "the congruences are inconsistent" are not errors in your code; they are facts about the request, and the caller needs to distinguish them from a malformed input. A token-refresh service that cannot derive an inverse, or a key schedule with inconsistent constants, should fail with a reason a security reviewer can act on.

The RSA round trip is the same discipline: generate, encrypt, decrypt, and **assert** the result equals the plaintext. A crypto routine that returns a number without checking it is a routine you cannot trust, and the check costs one line.
