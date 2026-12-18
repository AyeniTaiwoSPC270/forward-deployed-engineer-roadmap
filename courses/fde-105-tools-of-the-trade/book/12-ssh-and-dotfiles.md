# Keys, dotfiles, and a machine that is yours

> Your configuration is the part of your environment you carry between machines. Get it into version control once and every new laptop is twenty minutes instead of two days.

Three weeks in, your laptop has accumulated settings: a `.bashrc` with aliases, Git
configuration, an SSH key, editor settings, Python tooling. None of it is in a repository, so
none of it is backed up, and all of it disappears when the disk does.

This chapter is about the three things that make an environment portable: SSH keys instead of
passwords, dotfiles in version control, and a small set of aliases that earn their keystrokes.

## SSH: the key that replaces the password

SSH is how you will reach every server for the rest of the programme. Passwords are not the
mechanism; keys are.

A key pair is two files: a **private key** you never share, and a **public key** you give to
every server and service that should trust you. The maths is such that the server can verify
you hold the private key without ever seeing it.

```bash
$ ssh-keygen -t ed25519 -C "feyisayo@laptop"
Generating public/private ed25519 key pair.
Enter file in which to save the key (~/.ssh/id_ed25519):
Enter passphrase (empty for no passphrase):
```

- `ed25519` is the modern algorithm: shorter keys, better performance, no legacy baggage.
- Use a passphrase. It protects the private key if the laptop is stolen. `ssh-agent` means you
  type it once per session.
- Accept the default location, `~/.ssh/id_ed25519`.

Two files appear:

```
~/.ssh/id_ed25519        private — never copy this anywhere
~/.ssh/id_ed25519.pub    public  — safe to paste on the internet
```

Set the permissions once, because SSH refuses keys that others can read:

```bash
$ chmod 700 ~/.ssh
$ chmod 600 ~/.ssh/id_ed25519
$ chmod 644 ~/.ssh/id_ed25519.pub
```

On Windows these `chmod`s do less than on Linux, but Git Bash and OpenSSH still respect the
intent, and doing it keeps the habit.

### GitHub in three commands

```bash
$ cat ~/.ssh/id_ed25519.pub
ssh-ed25519 AAAAC3Nza... feyisayo@laptop
$ clip < ~/.ssh/id_ed25519.pub        # Windows: copy to clipboard
```

Paste that into GitHub → Settings → SSH and GPG keys → New SSH key. Then test:

```bash
$ ssh -T git@github.com
Hi feyisayo! You've successfully authenticated...
```

If you see that, SSH works. Clone with the SSH URL (`git@github.com:user/repo.git`), not the
HTTPS one, and you will never be asked for a password again.

:::box amber "The three SSH failures"
**`Permission denied (publickey)`** — the server does not have your public key, or you are
offering the wrong one. Check with `ssh -v git@github.com` and read which key it tried.

**`WARNING: UNPROTECTED PRIVATE KEY FILE`** — permissions too open. `chmod 600` the private key.

**`Host key verification failed`** — the server's fingerprint changed. This is a security
warning, not a bug. Investigate before deleting `~/.ssh/known_hosts`; deleting it blindly is
how people accept a man-in-the-middle.
:::

### `~/.ssh/config`: names instead of addresses

```sshconfig
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519

Host staging
    HostName 203.0.113.10
    User deploy
    Port 2222
    IdentityFile ~/.ssh/id_ed25519
```

Now `ssh staging` works, and `git clone git@github.com:...` uses the right key automatically.
This file is worth writing the day you get a second key.

## Dotfiles: your configuration, versioned

The files that start with a dot in your home folder are configuration. The important ones:

| File | Configures |
|---|---|
| `~/.bashrc` | aliases, `PATH`, prompt — read by interactive Bash |
| `~/.bash_profile` | login shell startup (Git Bash reads `.bash_profile` if present) |
| `~/.gitconfig` | Git identity, aliases, defaults |
| `~/.ssh/config` | SSH hosts |
| `~/.config/` | newer tools (starship, ruff, etc.) |

The dotfiles repository is a small Git repo containing these files, cloned to every machine,
with a script that links or copies them into place.

```bash
$ mkdir ~/dotfiles && cd ~/dotfiles
$ git init
$ cp ~/.bashrc ~/.gitconfig .
$ mkdir -p ssh && cp ~/.ssh/config ssh/config 2>/dev/null || true
$ cat > install.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ln -sf "$PWD/bashrc" "$HOME/.bashrc"
ln -sf "$PWD/gitconfig" "$HOME/.gitconfig"
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
ln -sf "$PWD/ssh/config" "$HOME/.ssh/config"
echo "linked dotfiles"
EOF
$ chmod +x install.sh
$ git add -A && git commit -m "Initial dotfiles"
$ git remote add origin git@github.com:you/dotfiles.git
$ git push -u origin main
```

Two cautions. **Never put private keys in the dotfiles repository** — only the public key and
the `config` file. And check what you are committing: `.bashrc` often contains tokens exported
by installers.

:::box red "The alias that broke the shell"
```bash
alias cd='cd ~/projects'
```

Now `cd ..` goes to `~/projects/..`, `cd /tmp` goes to `~/projects` ignoring the argument, and
`cd` inside scripts behaves differently depending on who is running them. Aliases cannot take
arguments; wrapping `cd` in one is always a mistake.

Use a function when you need arguments, and never override a builtin:
```bash
mkcd() { mkdir -p "$1" && cd "$1"; }
```
:::

## Aliases and functions worth having

```bash
# navigation
alias ll='ls -lah'
alias ..='cd ..'
alias ...='cd ../..'

# git
alias gs='git status --short'
alias gd='git diff'
alias gl='git log --oneline --graph --decorate --all'
alias gp='git push'
alias gco='git switch'

# safety
alias rm='rm -i'
alias cp='cp -i'
alias mv='mv -i'

# tools
alias py='python'
alias serve='python -m http.server 8000'
```

`rm -i` asks before every deletion. It is mildly annoying and it has saved every professional
who uses it at least once. `cp -i` and `mv -i` stop silent overwrites.

Functions, for anything with arguments:

```bash
mkcd() { mkdir -p "$1" && cd "$1"; }

# make a branch from current main, up to date
newbranch() {
  git switch main && git pull && git switch -c "$1"
}

# what is on this port?
port() { netstat -ano | grep ":$1 " ; }

# a new Python project in one command
newpy() {
  mkdir -p "$1" && cd "$1"
  python -m venv .venv
  echo ".venv/" > .gitignore
  git init -q
}
```

Each of these is a chore you did by hand ten times. That is the test for adding an alias: **has
this cost me more than five minutes across the last month?**

## The prompt

A useful prompt answers three questions at a glance: where am I, what branch am I on, and did
the last command succeed.

Git Bash's default shows path only. The cheapest upgrade is to add the branch to `PS1`:

```bash
parse_git_branch() {
  git branch --show-current 2>/dev/null
}

PS1='\[\e[32m\]\w\[\e[33m\]$(parse_git_branch)\[\e[0m\] $ '
```

If you want the polished version, install **starship** (`winget install Starship.Starship`, or
`curl -sS https://starship.rs/install.sh | sh`), add `eval "$(starship init bash)"` to
`.bashrc`, and get git status, Python version, exit codes and timings in one line. It is a
single binary and it works over SSH, which is more than most prompt themes manage.

## The test of a portable setup

The real measure: can you be productive on a machine you have never seen, in under an hour?

```bash
$ git clone git@github.com:you/dotfiles.git ~/dotfiles
$ ~/dotfiles/install.sh
$ source ~/.bashrc
```

Everything after that — editor settings via Settings Sync, Python via `pyenv` or the system
installer, keys copied from a password manager — should be a known list, not an adventure.

:::practice "Make this laptop reproducible"
1. Generate an SSH key, add it to GitHub, and clone one repository over SSH.
2. Create `~/dotfiles` with `bashrc`, `gitconfig`, `install.sh`; push it.
3. Move your five best aliases and two functions into `bashrc` and remove them from your head.
4. Add the git branch to your prompt, or install starship.
5. Delete a line from `.bashrc`, run `install.sh`, and confirm it comes back from the repository.
6. Write a `README.md` in the dotfiles repo listing what a new machine needs, in order.
:::

:::resources
READ | GitHub: Connecting to GitHub with SSH | https://docs.github.com/en/authentication/connecting-to-github-with-ssh | The exact steps, per platform

READ | Atlassian: Set up an SSH key | https://www.atlassian.com/git/tutorials/git-ssh | Clearer explanation of the key pair than most

WATCH | MIT Missing Semester, Lecture 5 (dotfiles section) | https://www.youtube.com/results?search_query=missing+semester+lecture+5+dotfiles | Portability, aliases and the reasoning

READ | Starship: configuration | https://starship.rs/config/ | If you want a prompt that shows branch and status
:::

Almost done. The last chapter is the one nobody teaches and everybody needs: what to do when
the terminal itself is lying to you.
