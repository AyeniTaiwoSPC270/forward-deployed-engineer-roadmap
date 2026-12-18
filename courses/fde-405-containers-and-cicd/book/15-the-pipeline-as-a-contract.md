# 15 · The pipeline as a contract

> A pipeline is a promise: this code, when it satisfies these conditions, becomes deployable. When the promise is vague, every release is a negotiation.

## What the pipeline promises

Four promises, and every stage either supports one or is decoration:

1. **If the checks pass, the change is deployable.** Not "probably", not "after a manual rebuild".
2. **If the checks fail, the change is not deployable**, and the reason is visible in one click.
3. **The artefact I deploy is the artefact that was tested.** Same digest, no rebuild.
4. **I can undo it in minutes**, without a new build.

Everything else — coverage badges, lint style rules, comments — sits under those four. A pipeline that satisfies them but has no coverage report is healthier than one with a beautiful dashboard and a manual deploy.

## Triggers: when each pipeline runs

| Event | Pipeline | Why |
|---|---|---|
| pull request | fast checks: lint, types, unit, build | feedback before merge |
| merge to main | full checks + image build + push | produce the deployable artefact once |
| tag / release | promote the artefact, no rebuild | the tested thing is the shipped thing |
| schedule | dependency refresh, base rebuild, scan | catch drift no commit caused |
| manual | deploy, rollback, restore drill | deliberate operations, logged |

Two mistakes to avoid: running the full suite on every branch push (slow, and people stop pushing), and building a fresh image at deploy time (the artefact tested and the artefact shipped diverge).

## Required checks and branch protection

A contract nobody enforces is a suggestion. Enforce it in the platform:

- the default branch requires a pull request;
- the required checks are the fast ones plus the build, named explicitly;
- force-push and deletion are blocked;
- one approval, and the author cannot approve their own;
- checks re-run on the merge result, not only on the branch head.

That last point is subtle and real: two approved branches can each pass and, merged, fail. A merge queue or a rebase check closes the gap. For a small team, "rebase before merge, checks run on the rebased head" is enough.

## Naming and visibility

A failing check called `build` is useless to someone who does not know the pipeline. Name checks by what they prove:

- `test / unit`
- `test / integration (postgres)`
- `image / build and scan`
- `deploy / staging`
- `verify / smoke`

Then a red X tells you which promise broke. This costs one line per job and saves a hundred conversations.

## Versioning the pipeline

The pipeline is code, in the repository, reviewed like code. Two consequences:

- **A change to the pipeline is a change to the deployment path.** It needs review by someone who will be on call.
- **The pipeline can be rolled back.** If a pipeline change breaks deploys, reverting it must restore the previous behaviour — which means the pipeline definitions are in git, not in a UI.

Platforms that expect you to click in a UI are convenient on day one and a liability in a client environment, where you need a diff to explain what changed. Prefer the file, and keep the file in the repo.

## The two-person version

Not every client has a platform team. A proportionate contract for two engineers:

```yaml
name: ci
on:
  pull_request:
  push: { branches: [main] }
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build --target test -t app:test .
      - run: docker run --rm app:test pytest -q
  image:
    if: github.ref == 'refs/heads/main'
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker buildx build --push -t ${{ vars.REGISTRY }}/app:git-${{ github.sha }} .
```

Thirty lines, four promises: tests gate the merge, the image is built once from main, it is tagged by commit, and the deploy step (a separate workflow) references that tag. That is a complete contract for a small team, and it will still be understandable in a year.

## What to write down for the client

> Merges to main require passing tests and a reviewed pull request. The image is built once from
> the merge commit, tagged `git-<sha>`, and deployed by digest. Rollback is a redeploy of the
> previous digest, which takes about 90 seconds. Any change to the pipeline itself is reviewed the
> same way as application code.

Four sentences, and it answers the questions a client's technical due diligence will ask: how do changes get in, can you prove what is running, can you undo, and who can change the process.

## Measuring whether the contract holds

Two numbers, every week:

- **How many merges to main had a failing check afterwards?** Should be zero; a non-zero number means the checks are incomplete.
- **How many deploys were not from a passing pipeline run?** Should be zero; anything else is a hole someone used to get unblocked, and it will be used again.

If either is non-zero, the contract is not real yet, whatever the YAML says.

:::resources
WATCH | GitHub Actions CI pipeline tutorial | https://www.youtube.com/results?search_query=github+actions+ci+pipeline+tutorial+docker | 30 min; triggers, jobs, and required checks
WATCH | Trunk based development and CI | https://www.youtube.com/results?search_query=trunk+based+development+ci+explained | 20 min; why main stays deployable
READ | About protected branches | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches | what to require, exactly
:::

:::practice "Write the contract"
1. Write the four promises for an application you own, then list which stage proves each one.
2. Add branch protection with the required checks, and prove a failing test cannot merge.
3. Measure two deploys: how long from merge to staging, and how long a rollback takes.
:::

:::checklist
- I can name the four promises my pipeline makes.
- Required checks are named for what they prove.
- The image is built once and deployed by digest.
- I know how many deploys bypassed the pipeline. It is zero.
:::
