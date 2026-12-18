# Modular arithmetic and the Euclidean algorithm

> Clock arithmetic is the only arithmetic a computer actually does with fixed-width integers. Understanding it explains checksums, hash slots, token expiry, and why `0.1 + 0.2` is not the interesting problem.

Modular arithmetic is arithmetic on the remainder. `a ≡ b (mod m)` means `m` divides `a − b`: 17 ≡ 5 (mod 12), because both are 5 o'clock. The congruence is an equivalence relation (chapter 5) on the integers, and the quotient — the set of remainders `0, 1, …, m−1` — is where all fixed-width computation lives.

## The four operations, and what survives

For a fixed modulus m, addition, subtraction and multiplication behave exactly as you expect:

```
(a + b) mod m = ((a mod m) + (b mod m)) mod m
(a · b) mod m = ((a mod m) · (b mod m)) mod m
```

That is why you can reduce at every step, which is what makes `pow(base, exponent, modulus)` fast: it never builds a number larger than `m²`.

**Division is the exception.** `a / b mod m` is not `a · b⁻¹` unless `b` has an inverse. The inverse `b⁻¹` exists exactly when `gcd(b, m) = 1`. With m = 12, 5 has an inverse (5·5 = 25 ≡ 1) and 6 does not: `6x ≡ 1 (mod 12)` has no solution, because the left side is always even. That single fact is why RSA picks a modulus with exactly two prime factors and why every encryption exponent must be coprime to φ(n).

Subtraction needs care in code: `(a - b) % m` in Python is always non-negative, but in C, Java and Go it can be negative. That is the source of the "negative index" bug in ring buffers and the "hash slot −1" crash.

## Modular exponentiation

Naive `base ** exponent % m` builds an astronomically large integer before reducing. Repeated squaring does it in `O(log exponent)` multiplications:

```python
def mod_pow(base, exponent, modulus):
    result = 1
    base %= modulus
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        base = base * base % modulus
        exponent >>= 1
    return result
```

`mod_pow(2, 10**18, 10**9+7)` finishes instantly, where `2 ** 10**18` would run out of memory. Python's built-in `pow(base, exponent, modulus)` is this algorithm in C, and you should always use it — but you should know what it does, because the bit-by-bit structure is the same one RSA uses.

## The Euclidean algorithm

`gcd(a, b)` is the largest integer dividing both. Euclid's algorithm is three lines and 2,300 years old:

```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def lcm(a, b):
    return a // gcd(a, b) * b      # divide first: overflow-safe in other languages
```

Why it works: any common divisor of a and b divides `a − qb = a mod b`, so the set of common divisors is unchanged when you replace `(a, b)` with `(b, a mod b)`. The remainder strictly decreases, so it terminates. The number of steps is `O(log min(a, b))` — Fibonacci pairs are the worst case, which is a fact worth remembering for lab sizing.

The **extended** Euclidean algorithm also finds the coefficients:

```python
def egcd(a, b):
    """Return (g, x, y) with a*x + b*y == g == gcd(a, b)."""
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y
```

That is Bézout's identity, and it is how you compute a modular inverse: if `gcd(a, m) = 1`, then `a·x + m·y = 1`, so `a·x ≡ 1 (mod m)` and `x` is the inverse. `pow(a, -1, m)` in Python 3.8+ does exactly this.

## Linear congruences and the CRT

`a·x ≡ b (mod m)` has a solution exactly when `gcd(a, m)` divides b; then there are `gcd(a, m)` solutions modulo m. A system with coprime moduli has a unique solution modulo the product (**Chinese Remainder Theorem**):

```
x ≡ 2 (mod 3),  x ≡ 3 (mod 5),  x ≡ 2 (mod 7)   →   x ≡ 23 (mod 105)
```

CRT is the reason a hash table can combine several small independent hashes into a large id, and it is the mechanism behind splitting a secret across several parties. Lab 5 asks you to implement it, because the algorithm is short and the failure mode — non-coprime moduli, no solution — is exactly the kind of thing that must be checked rather than assumed.

## Where this shows up

| Mechanism | The modulus is | What breaks without care |
|---|---|---|
| hash table slot | table size | negative remainders, bad size (powers of two vs primes) |
| checksum (ISBN, IBAN) | 10, 11, 97 | weights and check digit position |
| token expiry | 2³² seconds | wraparound in 2038 for signed 32-bit |
| UUID / id generation | 2^64, 2^128 | birthday collisions (chapter 6) |
| RSA | n = p·q | inverse must exist; p, q secret |
| consistent hashing | ring size | distribution skew, not collisions |

The rules of thumb: choose a modulus whose factors you understand; keep intermediate values below `m²`; and use `pow(x, -1, m)` rather than writing your own inverse unless you are learning — which, in lab 5, you are.

:::box green "Three checks before any modular code ships"
1. Is the modulus prime, or at least coprime to everything you invert? If not, `x⁻¹` may not exist.
2. Can any intermediate exceed the language's integer width? Python cannot overflow, but the database column can.
3. Are negative values possible on input? Normalise with `%` immediately, once, at the boundary.
:::

:::practice "Remainders you can check by hand"
1. Compute `3^100 mod 7` by hand using repeated squaring, then verify with `pow`.
2. Find all solutions to `6x ≡ 4 (mod 9)`, and explain using `gcd(6, 9) = 3` why there are exactly three.
3. Implement `egcd` and use it to compute `17⁻¹ mod 101`. Verify by multiplying.
4. Solve the CRT system `x ≡ 1 (mod 4)`, `x ≡ 2 (mod 5)`, `x ≡ 3 (mod 7)` by hand, then write the general solver. What happens if two moduli are both even?
5. A ring buffer uses `index % capacity` with capacity 8. A colleague changes capacity to 10 and deletes stop landing where they should. Explain, in terms of coprimality and distribution, what went wrong.
:::

Modular arithmetic is the first place where "it works for small numbers" stops being reassuring. The modulus is a design decision, and like every design decision in this book it should be written down with a reason.

:::resources
WATCH | Modular arithmetic and the Euclidean algorithm — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+modular+arithmetic+euclidean+algorithm | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
