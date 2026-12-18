# Reference notes for Lab 2

Each message below is what CPython 3.12 prints. Yours should match in kind, and usually in
wording.

## NameError

```
Traceback (most recent call last):
  File "errors.py", line 8, in <module>
    errors.missing_name()
  File "errors.py", line 4, in missing_name
    return undefined_variable_that_does_not_exist
NameError: name 'undefined_variable_that_does_not_exist' is not defined
```

The traceback points at the line that used the name, not at where it should have been
defined. The message tells you the exact identifier, which is why reading it beats guessing.

## TypeError

```
TypeError: can only concatenate str (not "int") to str
```

Two values of different types met an operator that does not mix them. The message names both
types, so the fix is always a conversion — `str(5)` or `int("5")`.

## KeyError

```
KeyError: 'beans'
```

The message shows only the missing key, quoted. Newer Pythons add a suggestion line when a
similar key exists, which is a hint, not a correction.

## FileNotFoundError

```
FileNotFoundError: [Errno 2] No such file or directory: 'this_file_does_not_exist.csv'
```

The path printed is the one the program actually tried, resolved against the current working
directory. If it looks right and the file exists, you are in the wrong folder.

## ZeroDivisionError

```
ZeroDivisionError: division by zero
```

No detail, because there is nothing to add. The interesting question is not the message but
why the denominator was zero: empty data, a filter that removed every row, a calculation done
in the wrong order.

## wrong_answer

No exception. `wrong_answer(2, 3)` returns `-1`. A test that calls the function and does not
assert the value passes; a person checking the total notices immediately.

## Which failures a test catches, and which only a person notices

| Failure | Test catches it? | Why |
|---|---|---|
| `NameError` | Yes | Any call fails |
| `TypeError` | Yes | Any call fails |
| `KeyError` | Yes, if the fixture includes the missing key | The call fails |
| `FileNotFoundError` | Yes | The call fails |
| `ZeroDivisionError` | Yes, if input includes zero | The call fails |
| `wrong_answer` | **Only** if the test asserts the expected value | It runs perfectly and lies |

That last row is the reason tests assert values rather than merely executing code, and the
reason this lab exists.
