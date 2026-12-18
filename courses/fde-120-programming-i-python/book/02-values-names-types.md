# Values, names, types

> A variable is not a box. It is a label tied to a value, and the string in chapter 4 will pull that knot apart properly.

Every Python program is made of values and the names that refer to them. That sounds trivial until something surprising happens — two names changing together, a number behaving like a string, `0.1 + 0.2` not being `0.3` — and the surprises all come from the same place: the distinction between the *value* and the *name*.

This chapter builds the model: what kinds of value exist, what you can do with each, and how names behave when there is more than one of them.

## The basic types

Python has a small number of built-in kinds of value, and you will use six of them constantly:

| Type | Example | What it is for |
|---|---|---|
| `int` | `42`, `-7`, `10**18` | whole numbers, arbitrarily large |
| `float` | `3.14`, `1e-6` | numbers with a fractional part, limited precision |
| `str` | `"hello"`, `'it\'s'` | text, a sequence of Unicode characters |
| `bool` | `True`, `False` | truth values |
| `NoneType` | `None` | "no value", deliberately |
| `list`, `dict`, `tuple`, `set` | `[1, 2]`, `{"a": 1}` | collections, chapters 6 and 7 |

Check any value's type with `type(x)`, and check whether it is an instance of a type with `isinstance(x, int)`. Do this in the REPL constantly; it is the fastest way to stop guessing.

:::box blue "Everything is an object"
In Python, a value is an object with a type, an identity and (usually) a value. `42` is an object. `"hi"` is an object. Functions are objects. Types are objects. That uniformity is why so much of Python feels consistent: anything you can name, you can pass to a function, inspect with `type()`, and store in a list.
:::

## Numbers are not one thing

`int` and `float` behave differently in ways that matter:

:::terminal
>>> 10 / 3
3.3333333333333335
>>> 10 // 3
3
>>> 10 % 3
1
>>> 2 ** 10
1024
>>> 0.1 + 0.2
0.30000000000000004
>>> 0.1 + 0.2 == 0.3
False
:::

Three things to take from that:

1. `/` always produces a float. If you want whole-number division, say `//` and mean it.
2. `%` is remainder, and it is how you check divisibility and cycle through indexes.
3. Floats are binary fractions and cannot represent `0.1` exactly. Never compare floats with `==`. Compare with a tolerance: `abs(a - b) < 1e-9`.

For money, never use floats. Use integer cents, or `decimal.Decimal`. This is not pedantry: a rounding error in a total is a customer complaint with a spreadsheet attached.

`int` has no overflow — `2 ** 1000` is fine — and that is a real advantage for the arithmetic in the algorithms course. `float` overflows to `inf` and can produce `nan`, which is never equal to itself and will ruin an average silently.

## Strings are sequences with opinions

A string is a sequence of characters, and like all sequences it can be indexed and sliced:

```python
word = "deployment"
word[0]          # 'd'
word[-1]         # 't'
word[0:4]        # 'depl'
word[4:]         # 'oyment'
len(word)        # 10
```

Strings are **immutable**: every method returns a new string.

```python
name = "  Ada Lovelace  "
name.strip()             # 'Ada Lovelace'
name                     # still '  Ada Lovelace  '
name.strip().upper()     # 'ADA LOVELACE'
```

Methods you will use weekly: `strip`, `split`, `join`, `replace`, `startswith`, `endswith`, `lower`, `upper`, `find`, `count`, `format`. Python has no separate "string builder"; `"".join(parts)` is the efficient way to assemble.

Concatenating in a loop is the classic performance mistake:

```python
out = ""
for row in rows:          # O(n²): every += copies the whole string
    out += row
```

Use `"".join(rows)`, which is O(n). For a thousand rows it does not matter; for a million it is the difference between a second and a minute.

**f-strings** are the formatting tool to learn first and use always:

```python
name, score = "Ada", 91.666
f"{name} scored {score:.1f}%"      # 'Ada scored 91.7%'
f"{42:>6}"                          # '    42'
f"{0.25:.0%}"                       # '25%'
```

They evaluate expressions inside braces, which is convenient and occasionally dangerous: `f"{user_input}"` is fine, but `f"{query}"` built into SQL is an injection. Formatting and query-building are different jobs; chapter 8 explains the difference.

## Names, references, and the thing that bites

Assignment binds a name to an object. It does not copy the object.

```python
a = [1, 2, 3]
b = a            # two names, one list
b.append(4)
print(a)         # [1, 2, 3, 4]  — surprise
```

To get a copy, say so: `b = a.copy()` or `b = list(a)`. This is the single most common source of beginner bugs, and it is not a Python quirk — it is what "reference" means. Chapter 6 goes deeper, including why `a = a + [4]` behaves differently from `a += [4]` for lists.

The same rule explains the famous default-argument trap:

```python
def add_item(item, bucket=[]):   # the list is created ONCE
    bucket.append(item)
    return bucket

add_item("a")   # ['a']
add_item("b")   # ['a', 'b']  — not ['b']
```

The default is evaluated when the function is defined, not when it is called. Use `bucket=None` and create the list inside. You will meet this in code review and in interviews; recognising it is worth more than memorising it.

## Truthiness

Every value has a truth value, and `if` uses it:

```python
if name:            # False for "", None, 0, 0.0, [], {}, set()
    print("has a name")
```

This is idiomatic and useful, and it is also a bug factory when `0` is a legitimate value:

```python
if count:                       # skips the check when count == 0
    report(count)
```

Write `if count is not None:` when zero is meaningful. The distinction between "absent" and "zero" is a data-modelling decision, and it shows up in every API you will ever build.

`is` compares identity, `==` compares value. Use `is` only for `None`, `True`, `False` and sentinels. `x is 1000` may be true or false depending on interning; `x == 1000` is the question you meant.

## Conversion, and when it fails

`int("42")` works. `int("42.0")` raises `ValueError`. `int(42.9)` truncates toward zero (it does not round). `str(42)` is `"42"`. `bool("False")` is `True`, because a non-empty string is truthy — a classic bug when parsing configuration.

Parsing input is therefore two steps: convert, and handle failure.

```python
def parse_port(text: str) -> int:
    try:
        port = int(text)
    except ValueError:
        raise ValueError(f"not a port number: {text!r}") from None
    if not 1 <= port <= 65535:
        raise ValueError(f"port out of range: {port}")
    return port
```

That function is eleven lines to do something `int()` does in one, and it is the right shape: it turns a vague crash into a message that names the value and the rule. Chapter 9 builds this into a discipline.

:::practice "Predict, then run"
Without running it, write down what each line prints. Then run it and explain every difference.

```python
x = 7
y = x
x = x + 1
print(y)

items = [1, 2]
alias = items
alias.append(3)
print(items)

a = "5"
b = 5
print(a == b, a == str(b))
print(bool("0"), bool(0))

print(0.1 * 3 == 0.3)
```

The point is not the answers. The point is finding which of your predictions was wrong and why — that gap is the actual lesson.
:::

## What good looks like

Good Python names values clearly, keeps types consistent (`user_id` is always an `int`, never sometimes a string), and converts at the boundary — where data enters the program — rather than in the middle. It uses f-strings for display, integers for money, `None` for absence, and `is None` for the check.

The mistakes in this chapter are not beginner mistakes that go away. They are the mistakes that produce production incidents in year three. Learning the model now is cheaper than learning it at 03:00.

:::resources
WATCH | Values, names, types — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+values+names+types | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
