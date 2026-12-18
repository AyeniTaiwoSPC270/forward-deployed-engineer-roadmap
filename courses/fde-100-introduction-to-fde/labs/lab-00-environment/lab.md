# Lab 0 — Prove your environment works

**Time:** 45 minutes · **Weight:** pass/fail, required · **Due:** before Lab 1

## Goal

Produce evidence that Python, pip, pytest, Git and your editor all work together on your
machine, so that no later lab fails for an environment reason.

This lab is boring on purpose. The first week of every self-taught career is lost to something
in this list, and the loss is invisible until it is expensive.

## The task

Create `submission/environment.json` with this shape, filled in from your own machine:

```json
{
  "python_version": "3.12.4",
  "python_executable": "C:/Python312/python.exe",
  "pip_version": "24.0",
  "pytest_version": "8.2.0",
  "git_version": "2.45.1",
  "venv_activated": true,
  "os": "Windows 11",
  "ram_gb": 8,
  "disk_free_gb": 42,
  "editor": "VS Code 1.90",
  "python_in_path": true,
  "github_push_works": true
}
```

Get the values from commands, not from memory:

```bash
python --version
python -c "import sys; print(sys.executable)"
pip --version
python -m pytest --version
git --version
```

`venv_activated` is `true` only if you ran these from inside an activated virtual environment
(your prompt shows `(.venv)`). `github_push_works` is `true` only if you have already pushed at
least one commit to a repository you created.

Then write `submission/environment.md`, three short sections:

1. **What I installed**, with versions.
2. **What broke**, and exactly what fixed it. If nothing broke, say so and describe one thing
   you checked twice because you did not trust it.
3. **Where my project folder is**, as an absolute path, and why you chose that location.

## Acceptance criteria

1. `environment.json` parses, has every key, and the versions match reality.
2. `python_executable` is an absolute path, and it is the same Python that `pip` installs into.
3. `venv_activated` is `true` and the venv path appears in `environment.md`.
4. `environment.md` names one concrete problem and its fix, or a deliberate double-check.
5. `github_push_works` is `true`, with the repository URL in `environment.md`.

## How it is marked

Pass or fail. A fail means one of the keys is untrue, which is worse than not submitting,
because it hides a problem until week 4.

## Hint ladder

1. **`python` opens the Microsoft Store.** Disable the App Execution Aliases for `python.exe`
   and `python3.exe` in Settings, then reopen the terminal.
2. **`pip install` works but `python -m pytest` does not.** You installed into a different
   Python. Compare `where python` with `pip --version`'s location.
3. **`git push` asks for a password and rejects it.** Use a personal access token as the
   password, or authenticate with the GitHub CLI.
4. **`venv_activated` is false.** Activate the environment, then run the commands *in that
   shell*, and copy the values from there.

## Running the tests

```bash
python -m pytest tests/ -v
```
