# From source to running program

> You type `python app.py` and something happens. Between those keystrokes and a running process sit four transformations, and knowing them explains a whole family of errors that otherwise look like magic.

## The four stages

Almost every language, however it presents itself, moves through the same four stages.

**Text.** A file of characters. Nothing executes it. This is the only form you edit.

**A representation the machine can act on.** Either machine code for the CPU, or bytecode for a virtual machine, or a syntax tree walked directly. The choice defines the language's family.

**A process with memory.** The loader maps the executable into memory, maps libraries, sets up the stack, and jumps to an entry point.

**Running instructions.** The CPU fetches, decodes, executes, and writes back, while the kernel interrupts it for I/O and scheduling.

The interesting differences are in stage two, and they explain why installation, startup time, error messages and portability differ so much between languages.

## Compiled, interpreted, and the honest middle

A **compiler** translates the whole program ahead of time into machine code. C, C++, Rust, Go. Errors are found before anything runs; the output is a binary tied to an operating system and a CPU architecture; the binary needs no compiler at runtime. `go build` produces one file you can copy to a server and run.

An **interpreter** reads the program and executes it, statement by statement. Classic Python, Ruby, the shell. Errors are found when the line is reached, which is why a Python program can run for ten minutes and then fail on an undefined name. The source needs the interpreter present at runtime.

The honest middle, where most modern languages live: **compile to bytecode, then interpret or JIT**.

- **Python** compiles `.py` to bytecode (`.pyc`) for a stack-based virtual machine, then interprets that bytecode. When you import a module, Python looks for a cached `.pyc` in `__pycache__`; if the source is newer, it recompiles. That is why the first import is slower and why deleting `__pycache__` fixes a certain class of stale-code confusion.
- **Java and C#** compile to bytecode for a virtual machine, which compiles hot paths to machine code at runtime (JIT). Fast after warm-up, slow for the first second.
- **JavaScript** is parsed and JIT-compiled by the engine, which is why V8 has warm-up curves and why a benchmark run once is meaningless.
- **TypeScript** is erased: types disappear and the output is JavaScript. A type error is a build error, not a runtime one, and no type exists at runtime.

This is the answer to "is Python compiled or interpreted?" It is both, in the same way a car is both a machine and a thing that burns fuel. The useful question is *when* the work happens and what you need at runtime.

## Why the runtime matters

A Python file needs a Python interpreter of a compatible version, plus every third-party package. A Go binary needs its libc (or nothing, if statically linked). A Node program needs Node and `node_modules`. A Java program needs a JVM.

That dependency list is a deployment constraint, and it is where "it works on my machine" comes from. The modern answers, in order of bluntness:

**Vendor the environment.** A virtual environment, `node_modules`, or a lockfile pins what is installed. It does not pin the interpreter itself.

**Containerise.** The image contains the interpreter, the libraries and the code, so the runtime is part of the artefact. This is why containers won: they eliminate a whole category of stage-two disagreement.

**Compile to a static binary.** The strongest guarantee, available in Go, Rust and (with work) Python via tools like PyInstaller. One file, no runtime, runs anywhere the kernel and architecture match.

Each has a cost. Containers add size, a build step, and a base-image patching obligation. Static binaries are large and can hide a C library dependency that only appears on an old kernel. The wrong choice is the one you did not make deliberately.

## Packages: what `pip install` actually does

When you run `pip install requests`, four things happen:

1. Pip resolves the package name and version against an index, following dependencies until it has a satisfiable set.
2. It downloads a **wheel** — a prebuilt archive — if one matches your Python version, OS and CPU. Otherwise it downloads a source archive and builds it, which needs a compiler and headers. This is why `pip install` sometimes fails on Windows and succeeds on Linux: no wheel, no compiler.
3. It unpacks the wheel into `site-packages`, a directory on the interpreter's import path.
4. It writes metadata recording what was installed and what it depends on.

Three practical consequences. **Resolution is not deterministic** unless you pin: `requests` alone can pull a different `urllib3` next month than it did today. A lockfile (`pip freeze`, `poetry.lock`, `uv.lock`) records the exact set, and CI must install from it. **Native wheels are platform-specific**: `psycopg2-binary` exists because compiling against libpq is a rite of passage nobody wants. **`site-packages` is shared per interpreter**, so two projects using the system Python fight over versions. That is the entire argument for one virtual environment per project, and it is not a style preference.

## PATH, again, at the moment of failure

`python app.py` does not run "Python". It runs the first `python` on `PATH`. On a machine with system Python, Homebrew, `pyenv` and a virtual environment, four candidates exist:

```bash
$ which -a python3
$ python3 -c 'import sys; print(sys.version); print(sys.executable)'
$ python3 -m pip --version
```

If a package is installed but not importable, those three commands find the mismatch in under a minute: you installed into one interpreter and ran another. The same is true for `node`, `npm` and global binaries. Print the executable before believing any theory.

## Reading a traceback, from the bottom

A Python traceback reads bottom-up for cause and top-down for path.

```
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    main()
  File "app.py", line 30, in main
    total = summarise(rows)
  File "app.py", line 18, in summarise
    return sum(r["amount"] for r in rows)
KeyError: 'amount'
```

The last line is the failure. The frame above it is where it happened (`summarise`, line 18). The frames above that are how you got there. So: read the last line, then the line number directly above it, then walk up only as far as you need to understand the input.

Two refinements worth internalising. `KeyError: 'amount'` means a row lacked that key; the bug is likely in the parser or the schema, not in `summarise`. And the frame line `return sum(r["amount"] for r in rows)` shows a generator expression, so the error surfaces at the `sum`, which is why the traceback points at line 18 rather than the line that created the bad row. The traceback tells you where the program noticed, not always where the mistake is.

## When you cannot see the source

You will spend years debugging code you did not write, some of it with no source at all. The same four stages give you a ladder: check the version and executable, check the installed dependency set, check whether the file on disk is the file being run (a stale `__pycache__`, a copied binary, a container image built before your fix), and only then read code. In production, the version string and the image digest are the two facts that turn a mystery into a task.

:::practice "Watch the four stages"
1. Run `python3 -c 'import sys; print(sys.executable, sys.version)'` and `which -a python3`. Note every interpreter.
2. Create `hello.py` that prints a name. Run it. Then delete `__pycache__` and import it from another file; compare timings with `time`.
3. `pip install requests`, then `python3 -m pip show requests` and `python3 -m pip --version`. Confirm the install and the run used the same interpreter.
4. Break a script deliberately and read the traceback bottom-up before reading the code. Write down what you concluded and whether it was right.
5. Copy a Python script into a folder with a stale `.pyc` of the same module. Observe which version runs.
6. Install one package in a virtual environment and the same package globally, at different versions. Print the version from both contexts.
:::

:::resources
WATCH | From source to running program — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+source+running+program | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the four stages and say where Python sits in them.
- I check `sys.executable` before believing "the package is installed".
- I read a traceback from the last line upward.
:::
