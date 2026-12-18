# Make, and the commands you stop retyping

> A repository with eleven setup steps in a README is a repository that only its author can run. The fix is not better documentation. The fix is one command that does the eleven steps, checked into the same commit as the code.

## The problem this solves

You join a project. The README says: create a virtual environment, install dependencies, copy the example config, run the migrations, seed the database, start the queue worker in one terminal, start the web server in another, and remember to pass `--reload` or your changes do nothing. Eight steps, two terminals, and every one of them is a chance to get it subtly wrong.

Now imagine a new engineer on their first morning, or you in six months, or the customer's IT person who has to run this on a locked-down Windows machine. Every undocumented variation becomes a support conversation. This is the same failure as a shell script that hides its errors: the knowledge lives in a person instead of in the repository.

A **task runner** is a file at the root of the repository that names the things you do repeatedly, so that the command is `make test` instead of a paragraph. It is not about build systems for C. It is about giving every repository the same three entry points.

## The four commands every repository should have

Before the tooling, the contract. Any repository you own should answer these with one command each:

| Command | Does | Must not |
|---|---|---|
| `make setup` | installs everything needed to run the project, from a clean clone | depend on anything already installed except the language runtime |
| `make test` | runs the full test suite exactly as CI does | silently skip tests when a tool is missing |
| `make run` | starts the app locally with the right environment | require undocumented manual steps first |
| `make check` | lint, type-check and format-check, no writes | reformat files behind your back |

`make check` versus `make fix` is worth separating early. One is safe to run in CI and safe to run before a commit; the other changes files and should be a deliberate act. Conflating them teaches people to distrust the check.

## A Makefile that behaves

Make is fifty years old, which is why it is everywhere and why its defaults are strange. Two rules make it usable: every target is `.PHONY`, and every recipe line starts with a real tab, not spaces. If you have ever seen `missing separator`, that was the second rule.

```make
.PHONY: setup test run check fix clean

PY ?= python3
VENV := .venv
BIN := $(VENV)/bin

setup:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements-dev.txt
	cp -n .env.example .env || true
	@echo "ready: run 'make test'"

test:
	$(BIN)/pytest -q

run:
	$(BIN)/python -m app

check:
	$(BIN)/ruff check .
	$(BIN)/mypy app

fix:
	$(BIN)/ruff check --fix .
	$(BIN)/ruff format .

clean:
	rm -rf $(VENV) .pytest_cache
```

On Windows with Git Bash, `$(VENV)/bin` is `.venv/Scripts`, and `cp -n` may not behave as you expect. That is the point of putting the difference in one file: you change one variable, not every README.

```make
ifeq ($(OS),Windows_NT)
BIN := $(VENV)/Scripts
endif
```

`make` itself is not installed by default on Windows. `winget install ezwinports.make` gives you it in Git Bash; on macOS it arrives with the developer tools; on Debian and Ubuntu, `build-essential`. If you cannot install it, the same contract works as `justfile`, as `taskfile.yml`, or as a `package.json` with scripts. The tool is negotiable; the entry points are not.

## What a task runner is not

It is not a place to hide logic. If a target is twelve lines of shell with conditionals, move it to `scripts/` and call the script. The Makefile is an index, and indexes are short by nature. When a target grows past about five lines, that is the signal that the logic wants a file with a shebang and its own tests.

It is also not a substitute for CI. The reason to have `make test` is that CI runs the same command you do. The moment CI runs `pytest tests/ -x --cov` and your Makefile runs `pytest -q`, you have two definitions of passing, and the green tick on your laptop means something different from the green tick on the pull request.

## Dependencies, and why `setup` is the hard target

Every task runner is easy until `setup`. Fresh-clone setup is where the hidden assumptions surface: a Python version, a system library, a database that must be running, a credential file. The test is brutal and cheap: clone the repository into a fresh directory, run `make setup`, then `make test`. Do it in a container or a second machine if you can. Every failure is an undocumented dependency, and every one you fix is a support ticket that never happens.

A useful discipline is to treat `setup` as idempotent. Running it twice should not fail or duplicate work. `cp -n`, `pip install` (which is already idempotent), `mkdir -p`, and `|| true` only where the failure genuinely does not matter. Idempotence is what makes it safe to tell a colleague "just run `make setup` again".

## The monorepo version

When the repository has more than one service, the top-level Makefile delegates rather than duplicates:

```make
.PHONY: setup test run

setup:
	cd api && make setup
	cd web && npm ci

test:
	cd api && make test
	cd web && npm test -- --run
```

Two rules keep this from becoming a maze. Every subproject exposes the same target names, so the top level is predictable. And the top-level target runs *all* subprojects even after one fails, collecting failures, because a developer wants both answers in one pass. Make stops at the first error by default; `make -k` keeps going, and a small wrapper script can print a summary at the end.

## Why an FDE should care more than most

You will spend your working life running other people's repositories on machines you did not choose. A customer hands you a tarball with a README last updated two years ago. The difference between a week of archaeology and an afternoon is whether the project has one entry point and whether it tells the truth about its dependencies.

The same instinct applies to the code you deliver. When you hand a system to a customer's team, `make setup && make test && make run` is the entire handover document. Anything else is a dependency on you, and a dependency on you is not a deliverable.

:::practice "Give a repository one door"
1. Take any project you already have and add a `Makefile` with `setup`, `test`, `check`, `run`.
2. Delete the setup instructions from the README and replace them with `make setup`.
3. Clone the repository to a fresh directory and run `make setup && make test` with no other preparation. Fix every failure.
4. Run `make setup` twice. It must not fail or duplicate anything.
5. Add a deliberate bug, run `make check`, and confirm the failure is loud and names the file.
6. Time a friend or yourself on a second clean clone. Under five minutes is the target.
:::

:::resources
WATCH | Make, and the commands you stop retyping — lecture (search: linux command line git) | https://www.youtube.com/results?search_query=linux+command+line+git+make+commands+stop+retyping | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every repository I own has setup, test, check and run as single commands.
- CI runs the same command my Makefile runs.
- I have proven setup works from a clean clone, twice.
:::
