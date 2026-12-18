# Bits, bases, and what a number actually is

> A `uint8` holds 256 values. Somewhere a team stored a count of 300 in one, and the audit found it eleven months later, when the number read 44.

Everything a computer stores is a finite sequence of bits, and almost every integer bug is a failure to ask how many values fit. This chapter is the arithmetic of representation: bases, two's complement, overflow, and why floating point does what it does.

## Bases are just grouping

Positional notation writes a number as a sum of digits times powers of the base. `472` in base 10 is `4·10² + 7·10 + 2`. The same number in base 2 is `111011000` = `256 + 128 + 64 + 16 + 8`, and in base 16 it is `1D8`, because `0001 1101 1000` groups into nibbles.

Hex is not a different number system; it is base 2 with four bits per digit, which is why addresses, colours, permissions and MACs are written in it. `0xFF` is 255, `0o755` is octal for file modes, and `0b1010` is binary in Python literals.

```python
int("1D8", 16)        # 472
hex(472)              # '0x1d8'
bin(472)              # '0b111011000'
format(472, "08b")    # '111011000' padded to 8
472 & 0b1111          # 8 — low nibble
472 >> 4              # 29 — shift right = divide by 16
```

Bit operations are the arithmetic of sets on a finite universe: `x & y` is intersection, `x | y` union, `x ^ y` symmetric difference, `~x & mask` complement. That is why permission masks are `r | w | x = 0b111` and a check is `mode & 0b010`.

## Fixed width, and two's complement

An n-bit unsigned integer holds `0 … 2ⁿ − 1`. An 8-bit counter wraps at 256 back to 0; a 16-bit one at 65,536; a 32-bit one at about 4.3 billion. That wraparound is the classic counter overflow.

Signed integers use **two's complement**: the top bit is negative weight. An 8-bit signed value `b₇b₆…b₀` equals `−b₇·2⁷ + Σ bᵢ2ⁱ`. So `1000 0000` is −128, `1111 1111` is −1, and the range is `−2ⁿ⁻¹ … 2ⁿ⁻¹ − 1` — asymmetric, because zero takes one of the 2ⁿ patterns and the remaining ones split unevenly.

Consequences worth knowing:

- Negation is `~x + 1`, which is why `-x == (~x + 1)` in any language with fixed-width integers.
- There is no negative zero, and `x == -x` only for zero (unlike IEEE floats).
- Addition is the same bit pattern operation for signed and unsigned; only interpretation differs, which is why a signed/unsigned mix-up produces a huge positive number where you expected −1.
- The range asymmetry means `abs(-128)` overflows in 8 bits.

Python has arbitrary precision integers, so `2**100` works and there is no overflow. That does not make overflow irrelevant: the moment the value is stored in a database column (`INT`, 2³¹−1), a JSON consumer (JS numbers lose precision above 2⁵³), or a C extension, the constraint returns. The 2018 incident where 19-digit ids were mangled by JavaScript's `Number` is the same overflow wearing a different hat.

:::box "The three widths that matter"
2³¹ − 1 = 2,147,483,647 (32-bit signed max). 2⁵³ (9,007,199,254,740,992) is where IEEE doubles stop representing consecutive integers — the JSON/JavaScript trap. 2⁶³ − 1 = 9,223,372,036,854,775,807 is the 64-bit signed max and the usual `BIGINT`. Store anything larger as a string if it will cross a JSON boundary.
:::

## Floating point, in the length it deserves

A float is `sign · mantissa · 2^exponent`, with 53 bits of mantissa in a double. That representation is exact for powers of two, and approximate for almost everything else: `0.1` is not representable in binary, so `0.1 + 0.2 == 0.30000000000000004`.

The rules that prevent money bugs:

1. **Never store money in a float.** Use integer cents, or `Decimal`.
2. **Never compare floats with `==`.** Compare `abs(a - b) < 1e-9`, with a tolerance appropriate to the magnitude.
3. **Know the precision limit.** A double has ~15–17 significant decimal digits; sums of many floats drift, so sum in a stable order (Kahan summation) when it matters.
4. **Watch the integer boundary.** Doubles represent integers exactly only to 2⁵³.

```python
from decimal import Decimal
Decimal("0.1") + Decimal("0.2")     # Decimal('0.3')
0.1 + 0.2                           # 0.30000000000000004
```

## Representation as a design decision

Choosing a width is choosing a maximum, and every maximum is a future incident:

- an 8-bit status column: 256 states, and the day someone needs 257;
- an auto-increment integer id: 2.1 billion rows, and the day you migrate to 64-bit;
- a 32-bit timestamp: 19 January 2038, for signed; 2106 for unsigned;
- a truncated UUID (64 bits): collisions at about 5 billion items, not never;
- a `varchar(255)`: the day a customer has a 256-character name.

The mathematical habit is to write down the range next to the type, and to ask what happens at the boundary. The engineer's habit is to use a type whose maximum is beyond the system's expected life. Both habits together are why serious systems use 64-bit ids and store timestamps in 64-bit seconds or ISO strings.

:::practice "Count the values"
1. Convert 2026 to binary and hex by hand, then verify with Python. How many bits does it need?
2. Compute the 8-bit two's complement of −37 by hand: invert, add one, check the value.
3. At 1,000 writes per second, how long until a 32-bit unsigned counter wraps? A 64-bit one?
4. Show in Python that `0.1 + 0.2 != 0.3`, then compute the same with `Decimal`. Which would you use for an invoice total, and why?
5. A JavaScript client receives `{"id": 9007199254740993}`. What does it parse, and what is the fix?
:::

Numbers are not abstract once they are stored. Width, sign and representation decide what your program can hold, and the failure is always at the boundary you did not write down.

:::resources
WATCH | Bits, bases, and what a number actually is — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+bits+bases+number | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
