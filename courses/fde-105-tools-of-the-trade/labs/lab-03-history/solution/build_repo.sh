#!/usr/bin/env bash
# build_repo.sh <target-dir> — replay the history required by Lab 3.
set -euo pipefail
IFS=$'\n\t'

target=${1:-repo}
mkdir -p "$target"
cd "$target"

git init -q -b main 2>/dev/null || { git init -q && git branch -M main; }
git config user.name "Lab Solution"
git config user.email "lab@example.com"

printf '# Customer report\n\nReads the customer'"'"'s orders and prints a daily summary.\n' > README.md
git add README.md
git commit -q -m "Add README"

printf '#!/usr/bin/env bash\nset -euo pipefail\necho "report"\n' > report.sh
chmod +x report.sh
printf 'generated at build time\n' > app.log
git add report.sh
git update-index --chmod=+x report.sh
git commit -q -m "Add pipeline script"

printf '*.log\n.venv/\n__pycache__/\n' > .gitignore
git add .gitignore
git commit -q -m "Ignore generated files"

printf 'keep me\n' > notes.txt
git add notes.txt
git commit -q -m "Add notes"

git rm -q notes.txt
git commit -q -m "Remove notes by mistake"

git restore --source HEAD~1 -- notes.txt
git add notes.txt
git commit -q -m "Restore notes"

git switch -q -c feature/docs
mkdir -p docs
printf '# Usage\n\nRun report.sh from the project root.\n' > docs/usage.md
git add docs/usage.md
git commit -q -m "Document usage"

git switch -q main
git merge -q --no-ff feature/docs -m "Merge branch 'feature/docs'"

git tag -a v1.0 -m "First usable version"

printf '# Summary\n\nOrders by day.\n' > summary.md
git add summary.md
git commit -q -m "wip"
git commit -q --amend -m "Add summary heading"
