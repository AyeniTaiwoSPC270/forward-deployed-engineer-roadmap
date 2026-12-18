# tools/ — how the programme documents itself

Nothing in `build/`, `PROGRAMME.md`, `CALENDAR.md`, `LINKEDIN-PLAYBOOK.md` or `progress/` is
written by hand. They are generated from `tools/programme.py` and the Markdown in `courses/`,
so a change to the schedule is one edit and four commands.

## Install once

```bash
python -m pip install markdown python-pptx pypdf pymupdf websocket-client requests
```

**Google Chrome** is required for PDF rendering — the PDF engine is Chrome's own print pipeline.
Without it the HTML is still written under `build/<course>/_html/`, just not printed.

## The map

`programme.py` is the single source of truth: six `TERMS`, 42 `COURSES` with code, title, weeks,
credits, page target, lab count and certifications, plus `week_start()`, `week_range()`,
`term_of_week()` and `totals()`.

```bash
python tools/make_programme.py   # PROGRAMME.md
python tools/make_calendar.py    # CALENDAR.md + progress/{weeks,labs,exams,certs,posts,interviews}.csv
python tools/make_linkedin.py    # LINKEDIN-PLAYBOOK.md + progress/posts.csv (610 posts)
```

Change a course here, then regenerate all three; never edit the generated files.

## The four volumes

`build.py` globs `courses/*/{book,labs,exams,answers,workbook}/manifest*.json` and prints one PDF
per manifest, plus a deck via `build_slides.py`.

```bash
python tools/build.py --course fde-100     # book, labs, exam, answers
python tools/build.py --all
python tools/build_slides.py --course fde-100
python tools/make_index.py                 # build/INDEX.md, counted from the PDFs
```

| Manifest | Output | Contents |
|---|---|---|
| `book/manifest.json` | `FDE-xxx-book.pdf` | cover, colophon, contents, parts, chapters |
| `labs/manifest.json` | `FDE-xxx-labs.pdf` | lab rules, lab specs, rubrics, hint ladders |
| `exams/manifest.json` | `FDE-xxx-exam.pdf` | the paper only |
| `answers/manifest.json` | `FDE-xxx-answers.pdf` | model answers, marking rules, self-test key |
| `deck/manifest.json` | `FDE-xxx-slides.pptx` | 16:9 deck, speaker notes |

A one-chapter volume (an exam) prints no contents page, by design.

## Checking

```bash
python tools/check_course.py --course fde-100
python tools/check_course.py --all
```

Validates structure, not quality: manifest files exist, every book chapter is listed, labs have
tests, the exam has a mark total and an answer book, the deck has ≥8 slides, no `TODO`/`TBD`
left in the volumes.

## Beyond the volumes

Six tools that do not build a book. None of them teach; they count, merge, print or publish
what the books already contain.

```bash
python tools/make_term_packs.py   # book+labs+exam+answers per course, then one pack per term
python tools/progress.py          # progress/STATUS.md from the CSVs in progress/
python tools/make_badges.py       # badges/BADGES.md, the badge register
python tools/make_certificate.py --name "Your Name"   # build/certificates/*.html
bash   tools/certificate_pdf.sh   # print those HTML files to PDF with Chrome
python tools/make_site.py         # site/data.js + data.json for the course site
python tools/set_video.py --course fde-400 --chapter 2 --id XXXXXXXXXXX
```

| Tool | Reads | Writes |
|---|---|---|
| `make_term_packs.py` | `build/<course>/*.pdf` | `FDE-xxx-pack.pdf`, `build/packs/*.pdf` |
| `progress.py` | `progress/*.csv`, `build/` | `progress/STATUS.md` |
| `make_badges.py` | `progress/*.csv`, `build/` | `badges/BADGES.md` |
| `make_certificate.py` | the same evidence | `build/certificates/*.html` |
| `make_site.py` | `courses/*/book/`, `site/videos.json` | `site/data.js`, `site/data.json` |
| `set_video.py` | your chosen YouTube ids | `site/videos.json` |

`progress.py`, `make_badges.py` and `make_certificate.py` award nothing on their own: a badge
needs the book built, every lab passed in `progress/labs.csv`, and the exam at 70 or above.

## Markdown dialect

Only these blocks exist. Do not invent others; anything else is printed literally.

````
:::resources
LABEL | Title | https://url | why it is worth the time
:::

:::box variant "label"      variants: note, warn, tip, key
text
:::

:::practice
prompt text
:::

:::checklist
- item one
- item two
:::

:::terminal
$ command
# comment
:::

:::pullquote
a sentence worth standing alone
:::

:::figure assets/diagram.svg "Figure 3. The request path"
:::

:::newpage
:::
````

`:::figure` inlines the SVG so diagrams stay vector and inherit the page palette. Images must be
SVG written by hand in `book/assets/` — no external images, no font surprises, no licence issues.

`:::checklist` items support inline `` `code` `` and `**bold**`. Chapters are separated by the
manifest, not by a marker.

## Deck format

`deck/deck.md` splits into slides on a line containing only `---`. Each slide: a `#` title, then
bullets, then optional `Notes:` paragraph for the speaker notes. Titles are truncated at 62
characters to fit the 16:9 layout.

## Theme

`theme.css` holds every colour, size and margin. Never set `@page { margin }` in `PAGE_CSS` —
Chrome ignores it and the page numbering breaks. Page geometry lives in `build.py`'s `PAGE_CSS`
as `@page { size: A4; margin: 0 }` plus explicit padding on the body.

Fonts: Georgia for prose, Consolas for code, both guaranteed by the print pipeline; no web fonts.

## Retired

`make_packs.py` generated the old 23-course packs from archived syllabi. Those courses are in
`courses/_archive/v1/` and the script is kept only so the archive can still be reprinted. New
courses are written by hand, one folder per course — see `courses/README.md`.
