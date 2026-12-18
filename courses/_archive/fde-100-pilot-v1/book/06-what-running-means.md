# What "running a program" means

> A program is text until something reads it. Understanding that sentence — and the three kinds of error it produces — is most of what separates someone who can code from someone who can debug.

## Four stages

:::figure assets/program.svg "The same four stages for Python, JavaScript, Go and everything else"
:::

A Python file is a text file. It has no power. `python hello.py` starts the interpreter, which
reads the file, checks it for syntax, and carries out the instructions one at a time. The
interpreter is itself a program, written mostly in C, which is a program written in assembly,
which the processor executes directly.

Three consequences follow, and they explain most beginner confusion.

**The file and the program are different things.** Editing a file does not change a running
program. You must stop it and start it again. This is why "I changed the code but the page
is the same" is almost always a process that was never restarted, or a browser serving a
cached copy.

**The interpreter reads top to bottom.** A function must be defined before it is called, at
the point where the call happens, not at the top of the file. Python will not run a function
you defined below the line that calls it.

**The program stops at the first uncaught error.** Unlike a spreadsheet, which shows `#DIV/0!`
in one cell and carries on, an uncaught exception ends the process. The rest of the file does
not run.

## The three kinds of error

Learning to name the kind of error you have is a skill that saves hours. They have different
causes, different messages, and different debugging strategies.

:::box plain "1. Syntax error — the interpreter could not understand the text"
```
  File "hello.py", line 3
    print("hello"
         ^
SyntaxError: '(' was never closed
```
Nothing ran. The interpreter stopped at the parse stage. The caret points at where it gave
up, which is often one line after the real mistake. Fix: count brackets, quotes and colons.
:::

:::box plain "2. Runtime error — the code was valid, the situation was not"
```
Traceback (most recent call last):
  File "hello.py", line 2, in <module>
    print(greeting)
NameError: name 'greeting' is not defined
```
The program started and then hit a line it could not carry out. `NameError`, `TypeError`,
`KeyError`, `FileNotFoundError` and `ZeroDivisionError` are the common ones. Fix: read the
traceback from the **bottom** upwards. The last line names the error; the line above it names
the file and line number. Then ask what the value actually was, not what you assumed.
:::

:::box plain "3. Logic error — the code ran, the answer is wrong"
No error message. No crash. The program printed `₦4,500` when it should have printed
`₦45,000`. These are the hardest bugs because the machine has no opinion about your intent.
Fix: print the intermediate values, or write a test that states the expected answer. This is
why FDE-225 exists, and why you will write tests from your third week.
:::

## Reading a traceback properly

A traceback is a stack: each entry is a function call, with the most recent call at the
bottom. Read it in this order:

1. **Last line:** the exception type and message. This is what went wrong.
2. **Second-to-last pair of lines:** the file and line number where it went wrong.
3. **The lines above:** how the program got there. Important when your own function was
   called from somewhere else.

The most common beginner mistake is reading only the first line, which is the outermost call
and almost never where the bug is.

## Values have types, and types have consequences

Python will tell you the type of anything:

```python
>>> type(42)
<class 'int'>
>>> type("42")
<class 'str'>
>>> type(4.2)
<class 'float'>
```

`42` and `"42"` are not the same thing. One is a number you can add to; the other is a piece
of text that happens to look like a number. Most `TypeError`s come from mixing them, and
most of those come from data read out of a file or a web form, where everything arrives as
text.

Two type facts that cost real money:

- **Money must not be a float.** `0.1 + 0.2` is not `0.3` in binary floating point. Store
  money as integer kobo or cents, or use `Decimal`. FDE-130 covers this properly; remember
  the rule now.
- **Text has an encoding.** A file is bytes; UTF-8 is the encoding that turns bytes into
  characters. A name with an accent can be five bytes where it looks like four characters.
  When you see `UnicodeDecodeError`, the file is not UTF-8 or you opened it with the wrong
  encoding.

## Exit codes and the two outputs

Every process ends with an exit code: `0` means success, anything else means failure. This is
how scripts chain: `command && next_command` runs the second only if the first succeeded.
It is also how CI knows your tests failed.

Processes write to two places, stdout and stderr. Print progress to stdout; print errors to
stderr. A program that mixes them makes logs useless.

## The Python you need this week

You do not need much to finish this course, and rushing ahead is a mistake. This is the
minimum:

```python
name = "Feyisayo"                 # a variable: a name for a value
count = 3                          # an integer
price = 1_500.50                   # a float (do not use for money in real work)
items = ["rice", "beans"]          # a list: ordered, changeable
order = {"item": "rice", "qty": 3} # a dictionary: named fields

def total(qty, unit_price):        # a function: input, work, output
    return qty * unit_price

if count > 2:                      # a branch
    print("bulk order")

for item in items:                 # a loop
    print(item)

print(total(count, price))
```

Everything else in Python is a variation on those six ideas. FDE-120 spends eight weeks on
them properly. This week you only need to read code that uses them and change one line
without breaking it.

:::practice "Break it on purpose"
Do this in a file called `error_lab.py`, in this order, and write down the exact message for
each:

1. Delete a closing bracket. Run it. Note the line number in the message versus where you
   deleted.
2. Reference a variable you never defined. Run it. Read the traceback bottom-up.
3. Print `"5" + 5`. Note the `TypeError`.
4. Compute `0.1 + 0.2 == 0.3`. Predict first, then run.
5. Add `1 / 0` at the end. Note that nothing after it runs.
:::

:::resources
WATCH | CS50P, Lecture 0 (functions and variables) | https://cs50.harvard.edu/python/ | 2 h; watch at 1.5× and type every example
WATCH | How to read a Python traceback | https://www.youtube.com/results?search_query=how+to+read+python+traceback | 10 min; this single skill saves more time than any other
READ | Python docs, "Errors and Exceptions" | https://docs.python.org/3/tutorial/errors.html | Read until "Handling exceptions", then stop
:::
