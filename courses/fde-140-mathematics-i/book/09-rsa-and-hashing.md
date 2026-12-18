# RSA, hashing, and why a modulus is a one-way door

> Multiplying two primes is easy. Factoring the product is not. Every login you have made today rests on that asymmetry, and it rests on nothing more exotic than modular exponentiation.

This chapter is two applications of chapter 8. RSA shows that modular arithmetic can be deliberately hard to invert. Hashing shows what happens when you invert something on purpose and the domain is bigger than the codomain. Both are worth understanding at the level of "what does this number mean", which is the level a forward deployed engineer needs when a customer asks why their JWT expired or their deduplication missed a row.

## RSA, with numbers small enough to check

**Key generation.**

1. Pick two primes, `p = 61`, `q = 53`.
2. `n = p·q = 3233`, and `φ(n) = (p−1)(q−1) = 3120`.
3. Choose `e = 17`, which is coprime to 3120 (`gcd(17, 3120) = 1`).
4. Find `d` with `17d ≡ 1 (mod 3120)`. Extended Euclid gives `d = 2753`, since `17 · 2753 = 46801 = 15 · 3120 + 1`.

Public key `(n, e) = (3233, 17)`. Private key `d = 2753`.

**Encrypt `m = 65`:** `c = 65^17 mod 3233 = 2790`.

**Decrypt:** `2790^2753 mod 3233 = 65`.

Both exponentiations are `O(log d)` multiplications, about 12 and 12 squarings' worth. Nobody factors 3233 by hand here — it is small — but for a 2048-bit n, factoring is beyond every computer on earth, and that is the entire security argument.

Why decryption works: `c^d = m^{ed} = m^{1 + kφ(n)} = m · (m^{φ(n)})^k ≡ m (mod n)` by Euler's theorem, provided `gcd(m, n) = 1`. The case `gcd(m, n) ≠ 1` (m divisible by p or q) is handled by CRT and is vanishingly unlikely for a random message.

:::box "What actually keeps RSA safe"
Not secrecy of the algorithm — that was published in 1977. The hardness of factoring, the length of the key, and the correctness of the padding. Textbook RSA as written above is **insecure**: it is deterministic (encrypt 65 twice, get the same ciphertext) and multiplicatively homomorphic. Real implementations use OAEP padding, which randomises the message first. Modern systems mostly use elliptic curves instead, for smaller keys at the same strength, but the modular structure is the same idea.
:::

## The one-way door

The asymmetry is worth naming precisely:

- **Forward:** given m, e and n, computing `m^e mod n` is fast (`O(log e)` multiplications).
- **Backward:** given c, e and n, recovering m is believed to require factoring n, which is slow.

A **trapdoor** is extra information that makes the backward direction fast: here, `d`, which requires `φ(n)`, which requires p and q. Lose p and q and you have lost the ability to decrypt — which is why losing an RSA private key is unrecoverable, not merely inconvenient.

This is the same structure as a hash function, minus the key: hashing is easy forward and (believed) hard backward, but *no* trapdoor exists, which is why password hashes are one-way by design and cannot be "decrypted" by support.

## Hashing: many to one, on purpose

A hash function maps arbitrary data to a fixed-size value. Three properties matter, and they are not the same:

1. **Deterministic:** same input, same output, always (and across processes, for persisted hashes).
2. **Uniform:** outputs spread evenly, so buckets are balanced.
3. **Avalanche:** one changed bit changes about half the output bits, so near-identical inputs do not collide predictably.

Python's `hash()` for strings is randomised per process (since 3.3) to prevent hash-flooding attacks — which means `hash("abc")` differs between runs and **must never be persisted** or used for a stable id. `hashlib.sha256` is stable; use it for anything stored.

**Collisions are guaranteed** by the pigeonhole principle (chapter 6), since the domain is infinite and the codomain is 2^256. The only questions are how often and whether an adversary can cause them. For a good 64-bit hash, the birthday bound gives a 50% collision chance at about `1.177 · √(2^64) ≈ 5.4 × 10^9` items. For 128 bits, about `2 × 10^19` — beyond any table you will build.

**Modulo bias.** If you map a uniform 32-bit hash to 10 buckets with `% 10`, the bias is about 1 in 4 billion — irrelevant. Map to 3 buckets and the bias is about 1 in 1.4 billion — still fine. But map a 4-bit value (0–15) to 10 buckets and buckets 0–5 get twice the items of 6–9. The rule: the hash must be much wider than the modulus, and the modulus should not share factors with the hash's range.

## Where the two ideas meet

| Task | Mechanism | The trap |
|---|---|---|
| password storage | salted slow hash (bcrypt, argon2) | fast hashes are brute-forceable |
| API key lookup | SHA-256, indexed | storing the key itself leaks it |
| dedup rows | stable hash of normalised fields | normalisation drift creates false negatives |
| sharding | hash(key) mod shards | resharding moves everything (use consistent hashing) |
| cache key | serialise inputs deterministically | dict order or float formatting changes the key |
| JWT signature | HMAC or RSA/ECDSA | `alg: none` and key confusion |

The last row is the one that produces incidents. A JWT is a signed claim; the signature check must pin the algorithm, because an attacker who can choose `alg` can choose "none". That is a logic problem (chapter 3) expressed as a crypto problem, and it is why "verify the signature" is not a complete requirement — "verify the signature with the expected algorithm and key" is.

## Passwords, in one paragraph

Never store a password, or a fast hash of one. Store `bcrypt`/`argon2` output with a per-user salt, because the attacker's advantage is offline guessing at billions per second, and a slow hash with a work factor turns an afternoon into centuries. The maths is the same modular story — but the defence is time and salt, not secrecy of the function. A salted hash also makes identical passwords hash differently, which defeats rainbow tables.

:::practice "Check the arithmetic yourself"
1. Verify the RSA example: compute `65^17 mod 3233`, then `2790^2753 mod 3233`, and confirm `17·2753 mod 3120 = 1`.
2. Factor `n = 3233` and recover `d` from scratch. How long did it take, and how does that scale to a 617-digit n?
3. Take 100,000 random strings, hash with `hashlib.sha256`, map to 16 buckets with `% 16`, and plot the counts. Then map the first 4 bits of the digest to 10 buckets and plot again — explain the second histogram.
4. A dedup job hashes `(name, email)` without normalising case or whitespace. Construct two rows that should match and do not. Which hash property is fine and which assumption failed?
5. Explain why `hash("abc")` must not be stored in a database column, and what to use instead.
:::

Two habits from this chapter: never design a scheme whose security depends on a step you cannot do quickly in reverse, and never store anything that a hash was computed from. Both are one-line checks in a design review, and both are routinely skipped.

:::resources
WATCH | RSA, hashing, and why a modulus is a one-way door — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+rsa+hashing+modulus+way+door | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
