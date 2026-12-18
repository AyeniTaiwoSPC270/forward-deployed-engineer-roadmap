# How this lab manual works

## What you are building

Four standard-library Python modules that check the documents a client inherits. The point is not to automate writing. It is to make the defects visible: a sentence too long to hold, a README with no test instructions, a runbook step with no expected output, an incident update with no next time. Once a machine can flag them, you cannot unsee them.

- **Lab 1 — Prose linter.** Length, passive voice, unexplained acronyms.
- **Lab 2 — README audit.** Sections, fences, TODOs, bare commands, links.
- **Lab 3 — Runbook validator.** Required sections, placeholders, expected output, destructive steps.
- **Lab 4 — Incident updates.** Duration, cadence, overdue detection, the four-line format.

74 hidden tests across the four. All standard library, all offline, all deterministic.

## The rules

1. **The interface is fixed.** Each `lab.md` lists exact names and signatures. The hidden tests import your module and call them.
2. **Validate at the boundary.** Bad input raises `ValueError` naming the argument.
3. **Test with real documents.** After the hidden tests pass, run your tool on a real README, runbook, and incident update. A linter that only passes fixtures has not been used.
4. **No external parsers.** No markdown libraries. The point is to learn what the format actually is.
5. **Do not edit the tests.** Build in `solution/`, copy to `submission/`, run the suite.

## Running the tests

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | What earns the marks |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% is the pass line |
| Real-document report | 25% | Run each tool on a real artefact and list what it found |
| Rewrite | 15% | Fix the defects in one real document and show the before/after |
| Oral defence | 10% | Explain one heuristic and its false positives |
| Public artefact | 10% | Publish one tool with a README and examples |

A tool that passes the tests but flags ordinary prose as passive voice has failed the real-document report, whatever the suite says.

## What "done" looks like

- Tests green.
- Each tool has been run on at least one real document.
- You can name a false positive your heuristic produces and say why you accepted it.
- One document you own is measurably better: shorter sentences, defined acronyms, a rollback section that did not exist before.
