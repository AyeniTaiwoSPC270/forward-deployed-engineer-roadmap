# Bits: masks, sets, and the arithmetic under everything

> Every value you have used is bits with an interpretation. Bit operations are the closest you get to the machine without leaving your language, and they solve a surprising number of practical problems in one line.

## The operators

Six operators, and two of them are the ones people forget.

| Operator | Name | Example | Result |
|---|---|---|---|
| `&` | AND | `0b1100 & 0b1010` | `0b1000` |
| `\|` | OR | `0b1100 \| 0b1010` | `0b1110` |
| `^` | XOR | `0b1100 ^ 0b1010` | `0b0110` |
| `~` | NOT | `~0b1100` | `-0b1101` (two's complement) |
| `<<` | left shift | `0b0011 << 2` | `0b1100` |
| `>>` | right shift | `0b1100 >> 2` | `0b0011` |

Two facts to internalise. `x & (1 << k)` tests bit k; `x | (1 << k)` sets it; `x & ~(1 << k)` clears it; `x ^ (1 << k)` toggles it. And in Python, integers are arbitrary precision, so `~x` is `-x - 1` and there is no 32-bit wrap unless you mask with `& 0xFFFFFFFF`.

## The idioms worth memorising

```python
x & 1                 # odd?
x >> 1                # divide by 2, floor
x << 1                # multiply by 2
x & (x - 1)           # clear the lowest set bit
x & -x                # isolate the lowest set bit
x & (x - 1) == 0      # is a power of two (and x != 0)
x.bit_count()         # number of set bits (Python 3.10+)
x.bit_length()        # bits needed to represent x
```

`x & (x - 1)` is the workhorse. Subtracting one flips the lowest set bit to 0 and everything below it to 1; ANDing therefore removes exactly one set bit. Loop it and you count set bits in O(number of ones) rather than O(number of bits):

```python
def count_ones(x):
    n = 0
    while x:
        x &= x - 1
        n += 1
    return n
```

`x & -x` isolates the lowest set bit because negation in two's complement flips all bits and adds one, which leaves the low run unchanged and flips everything above. That trick is the core of Fenwick trees.

## Bits as a set

A 64-bit integer is a set of 64 booleans at 8 bytes, with union, intersection and difference as single instructions. For dense sets of small integers, nothing is faster.

```python
READ, WRITE, DELETE, ADMIN = 1 << 0, 1 << 1, 1 << 2, 1 << 3

def has(perms, flag):
    return perms & flag

def grant(perms, flag):
    return perms | flag

def revoke(perms, flag):
    return perms & ~flag

def toggle(perms, flag):
    return perms ^ flag
```

This is how file permissions are represented on Unix (`rwx` is three bits), how feature flags are sometimes packed, and how a chess engine represents a board. The rules for using it in an API: name the flags as constants, never accept a raw integer from a user, and document that the value is a bitmask rather than a count.

The limit is 64 (or a few hundred with Python's big integers). For sparse sets, a `set` is better; for dense sets up to a few thousand, a `bytearray` of bits is the usual compromise.

## XOR, the operator with a party trick

Three properties: `a ^ a = 0`, `a ^ 0 = a`, and XOR is associative and commutative. Together they give the party trick:

```python
def single_number(nums):
    result = 0
    for n in nums:
        result ^= n
    return result

# [4, 1, 2, 1, 2] -> 4
```

Every pair cancels, and the unpaired value remains. O(n) time, O(1) space, no hash set. The same reasoning finds the one missing number in a range, or the one duplicated number in a list where every other appears once.

XOR is also a weak checksum and a cheap reversible obfuscation — not encryption. `x ^ key` with a repeated key is trivially broken by frequency analysis; never use it for secrets.

## Subsets and bitmask dynamic programming

An n-element set has 2^n subsets, and each can be represented by an integer from 0 to 2^n − 1. Iterating them is a loop:

```python
for mask in range(1 << n):
    for i in range(n):
        if mask & (1 << i):
            ...   # element i is in this subset
```

This is the foundation of bitmask DP: the classic travelling-salesman over 15 cities in O(2^n · n²), assignment problems, and any DP whose state is "which subset have I used". The complexity is exponential, so n stays small — 20 is 1,048,576 states, 25 is 33 million and too many.

The subset-sum-over-subsets trick is worth knowing if you meet it: iterate all masks, then all submasks of each with

```python
sub = mask
while sub:
    ...
    sub = (sub - 1) & mask
```

Total work is 3^n, not 4^n, which is the difference between feasible and not at n = 18.

## What the machine actually does

At the bottom, everything is these operations: addition is XOR plus carry, comparison is subtraction and a sign bit, multiplication is shifts and adds. Floating point has its own bit layout — sign, exponent, mantissa — which is why `0.1 + 0.2 != 0.3`, why `NaN != NaN` (the comparison is not a number), and why `-0.0 == 0.0` is true while their bit patterns differ.

Integer overflow is the classic security bug. In C, `int` arithmetic wraps silently; a length check that passes at `INT_MAX - 10` and then adds 20 can allocate a tiny buffer and write past it. Python and JavaScript avoid this by using arbitrary precision or doubles, at a cost. When you move between languages, the bit width is a behaviour change, not a detail.

## Endianness, in one paragraph

A 32-bit integer `0x01020304` in memory is either `01 02 03 04` (big-endian) or `04 03 02 01` (little-endian). Almost every machine you will touch is little-endian, and almost every network protocol is big-endian ("network byte order"). You meet this when parsing binary files or packets: `struct.unpack(">I", data)` reads big-endian, `"<I"` little-endian, and guessing wrong gives a number that is plausible and wrong. Read the spec, do not guess.

## When to use bits, and when not to

Use them for: dense boolean sets, permissions, feature flags, compact serialisation, competitive programming states, low-level protocols, and hashing internals. Use them when the operation is genuinely about the representation.

Do not use them for: ordinary logic that a boolean expresses more clearly, arithmetic that `*` and `//` express more clearly, or premature memory optimisation in a program whose bottleneck is a network call. A reviewer who has to decode `x >> 3 & 7` to understand your code is paying a cost you did not budget.

The test: would a comment be needed? If yes, and the gain is not measured, write the clear version.

:::practice "Get fluent in six operators"
1. Write `is_power_of_two`, `lowest_set_bit`, `clear_lowest_bit` without looking them up, then test on 0, 1, 2, 8, 12, 1024.
2. Implement permissions with four flags; grant, revoke and test. Print the mask in binary.
3. Solve "single number" with XOR, then with a set. Explain the space difference.
4. Enumerate all subsets of a 10-element list with bitmasks. Count them and verify 1,024.
5. Use `struct` to read a 4-byte big-endian and little-endian integer from the same bytes. Show both values.
6. Explain why `0.1 + 0.2 != 0.3` using the float bit layout, in three sentences.
:::

:::resources
WATCH | Bits: masks, sets, and the arithmetic under everything — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+bits+masks+sets+arithmetic+under+everything | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can set, clear, test and toggle a bit without a reference.
- I know `x & (x - 1)` and `x & -x` and what each is for.
- I use bits when the representation is the point, and clear code when it is not.
:::
