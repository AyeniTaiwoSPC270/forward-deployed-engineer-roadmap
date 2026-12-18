# Editors that pay rent

> You will spend more hours in an editor than in any other program for the next three years. A week of learning the keyboard saves months of reaching for the mouse.

There are two editors worth your time in this programme: **VS Code**, which you will use for
Python and most day-to-day work, and **Vim**, which you will use because every server you SSH
into has it and because its editing model makes you faster at text.

This is not a religious war. It is a division of labour: VS Code for projects, Vim for quick
edits and remote machines, and a shared set of keyboard habits that work in both.

## Why editors matter more than they look

Editing code is not typing. It is moving, selecting, renaming, indenting, deleting a function,
reordering arguments, and searching. Typing is a small fraction. An editor that makes movement
and transformation cheap changes how you think: you refactor because it costs three keystrokes,
not because you scheduled time for it.

The measurable version: a programmer who uses `ciw` to replace a word, `dd` to delete a line,
and `.` to repeat the last change does in one second what takes eight with a mouse. Over three
years that is not a productivity slogan; it is thousands of small decisions made differently.

## VS Code: the setup that matters

Install from `code.visualstudio.com`. On Windows, tick "Add to PATH" so `code .` works from
Git Bash — that one checkbox is the difference between the terminal and the editor being one
tool or two.

Extensions worth having on day one, and no more:

| Extension | Why |
|---|---|
| Python (Microsoft) | language server, debugging, test discovery |
| Ruff | linting and formatting, fast, replaces five other tools |
| GitLens | inline blame and history; useful, easy to over-read |
| Even Better TOML / YAML | config files are everywhere |
| ShellCheck | catches shell bugs as you type |
| Error Lens | shows the error text on the line, not in a panel |

That is six. Extension collecting is a hobby, not a skill. Each one costs startup time and
adds a thing that can break; add one when you feel the absence of it, not before.

### Settings that are not optional

```json
{
  "editor.formatOnSave": true,
  "editor.rulers": [88],
  "files.trimTrailingWhitespace": true,
  "files.insertFinalNewline": true,
  "files.eol": "\n",
  "terminal.integrated.defaultProfile.windows": "Git Bash",
  "python.testing.pytestEnabled": true
}
```

- `formatOnSave` removes a whole class of review comments.
- `files.eol: "\n"` stops Windows from committing CRLF into a repository (chapter 13).
- The Git Bash terminal profile means `Ctrl+`` opens the same shell this book taught you,
  with the same `PATH`.

### The commands worth learning first

`Ctrl+Shift+P` opens the command palette — every feature, by name, without a menu. It is the
answer to "where is that setting". Then:

| Keys | Action |
|---|---|
| `Ctrl+P` | go to file |
| `Ctrl+Shift+F` | search across the project |
| `Ctrl+`` | integrated terminal |
| `F12` | go to definition |
| `Shift+F12` | find all references |
| `F2` | rename symbol everywhere |
| `Ctrl+/` | toggle comment |
| `Alt+Up/Down` | move a line |
| `Ctrl+D` | select next occurrence of the word |
| `Ctrl+Shift+L` | select all occurrences, then type once |

`Ctrl+D` and `Ctrl+Shift+L` are the multi-cursor edits that replace twenty manual changes.
`F2` is the safe rename: it uses the language server, so it renames the variable, not the
string that happens to say the same word.

:::box blue "Debugging instead of print statements"
VS Code's Python debugger lets you pause a program on a line (`F9`), inspect variables, and
step (`F10` over, `F11` into). For anything that takes more than two prints to understand, the
debugger is faster.

Set a breakpoint, run with `F5`, and look at the actual values rather than the ones you assume.
This is the same skill the oral defence tests: can you say what the program is doing right now,
with evidence?
:::

## Vim: the twenty commands that cover everything

Vim's model is **verb plus motion**: an action and a range. `d` is delete, `w` is a word, so
`dw` deletes a word. Learn four verbs and four motions and you have sixteen commands.

```bash
vim file.txt
```

You start in **normal mode**, where keys are commands, not text. Press `i` to **insert**.
Press `Esc` to come back. If you are ever lost, press `Esc` twice and type `:q!` to leave
without saving.

### Motions

| Key | Moves |
|---|---|
| `h j k l` | left, down, up, right |
| `w` / `b` | next word / back a word |
| `0` / `$` | start / end of line |
| `gg` / `G` | top / bottom of file |
| `5G` | line 5 |
| `Ctrl+d` / `Ctrl+u` | half page down / up |
| `f<char>` | jump to the next occurrence of a character on the line |

### Verbs

| Key | Does |
|---|---|
| `d` | delete (cut) |
| `c` | change (delete and insert) |
| `y` | yank (copy) |
| `p` | paste |
| `>` / `<` | indent / outdent |
| `v` | visual select |

Combine them: `dw` delete word, `dd` delete line, `d$` delete to end of line, `ciw` change
inner word (the one you use constantly), `ci"` change inside quotes, `yy` copy line, `5dd`
delete five lines, `ggdG` delete the whole file.

### The rest of the survival kit

| Command | Does |
|---|---|
| `:w` | save |
| `:q` | quit |
| `:wq` or `ZZ` | save and quit |
| `:q!` | quit without saving |
| `/text` then `n` | search, next match |
| `:%s/old/new/g` | replace everywhere |
| `u` / `Ctrl+r` | undo / redo |
| `.` | repeat the last change |
| `Esc` | back to normal mode |

`.` is the one that changes how Vim feels. Delete a word with `dw`, move somewhere, press `.` —
it deletes another. Repeat a rename, a delete, an indent, a paste, as many times as you like,
one key.

:::box amber "The Vim trap"
You are in Vim, you type text, and everything goes wrong: `dddddd` appears, the screen fills with
`~`, `:wq` is on the screen as literal text. You are in insert mode without knowing it, or in
normal mode without knowing it.

The reset is always the same: press `Esc` several times, then type `:q!` and press Enter. You
lose unsaved changes; you lose nothing else. Then open the file again and practise in normal
mode deliberately.
:::

### Vim on a server, which is the real reason

```bash
$ ssh user@server
$ vim /etc/nginx/nginx.conf
```

No VS Code, no extension, no GUI. The twenty commands above are enough to fix a config file at
midnight. This is why the course teaches Vim even though you will mostly write Python in VS
Code: the machine that is broken will not offer you a graphical editor.

## Sharing muscle memory

VS Code's Vim extension gives you Vim keys in VS Code. Use it if you already know Vim; skip it
for the first month, because two conflicting sets of habits is worse than either.

What transfers regardless of editor:

- **`Ctrl+P` / `:e`** — open a file by name, without the file tree.
- **`Ctrl+Shift+F` / `:grep`** — search the project.
- **Multi-cursor / `ciw` + `.`** — change many instances without retyping.
- **Format on save / `gg=G`** — never argue about indentation in a review again.
- **The terminal inside the editor** — so tests run where the code is.

## The habit to build this week

Pick **one** editor action you currently do slowly and replace it for a week. Suggested order:

1. `Ctrl+P` instead of clicking through folders.
2. `Ctrl+D` instead of find-and-replace for a variable rename.
3. `F2` instead of manual rename.
4. `ciw` instead of select-word-and-retype in Vim.
5. `Ctrl+`` instead of switching windows to run tests.

One at a time, until it is automatic. That is how editor skill accumulates without a month of
tutorials.

:::practice "A week of deliberate editing"
1. Install VS Code, add only the six extensions above, and set the six settings.
2. Open a project, use `Ctrl+P` to open five files without touching the mouse.
3. Use `F2` to rename a variable in a Python file and confirm `git diff` shows only the
   intended change.
4. Spend twenty minutes in `vimtutor` (type `vimtutor` in Git Bash) — it is built in and
   interactive.
5. Delete a function in Vim with `dd` and `5dd`, undo with `u`, redo with `Ctrl+r`.
6. Write down the three operations you did slowest, and practise only those tomorrow.
:::

:::resources
PRACTISE | vimtutor (built in) | run `vimtutor` in Git Bash | Twenty minutes, interactive, no installation

WATCH | MIT Missing Semester, Lecture 3: Editors (Vim) | https://www.youtube.com/results?search_query=missing+semester+lecture+3+editors+vim | 50 min; the verb-motion model explained properly

READ | VS Code: Basic Editing and Code Navigation | https://code.visualstudio.com/docs/editor/codebasics | The official docs, short and accurate

PRACTISE | Vim Adventures (free first levels) | https://vim-adventures.com | Gamified motions; useful for the first hour only
:::

The editor is set up. The last piece of the toolkit is the machine around it: keys, shells and
configuration that follows you to every server.
