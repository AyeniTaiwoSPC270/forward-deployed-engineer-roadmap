# The course site

One page per course, every chapter's videos embedded, and the PDFs one click away. This folder
is a **data layer plus a reference front end**. Change the design as much as you like; keep
`make_site.py` as the thing that fills it.

## Files

| File | Owner | What it is |
|---|---|---|
| `data.js`, `data.json` | generated | every course, part, chapter and video, plus the PDF paths |
| `index.html`, `app.js` | yours | the list of 42 courses, grouped by term, with a filter |
| `course.html`, `course.js` | yours | one course: parts, chapters, video cards, PDF links |
| `style.css` | yours | all the styling, in one file, no framework |
| `videos.json` | `tools/set_video.py` | your chosen video ids, merged into `data.js` at build time |

`data.js` exists so the site opens from `file://` with no server: a browser blocks `fetch` of a
local file, but a `<script>` tag works. `data.json` is the same data for anything else.

## Build it

```bash
python tools/make_site.py              # data.js + data.json
python tools/make_site.py --copy-pdfs  # also copy every PDF into site/files/ (for hosting)
```

Then open `site/index.html` in a browser.

## Videos: search link first, embedded later

The books name a topic per chapter, not a video, so a chapter starts with a YouTube **search**
link. A search is not a promise: the first result changes, and half of them are wrong for the
book. So the site embeds only videos that have been chosen on purpose:

1. Watch the chapter's videos, keep the one that teaches the chapter (480p is fine).
2. Copy the id: in `https://www.youtube.com/watch?v=dQw4w9WgXcQ`, the id is `dQw4w9WgXcQ`.
3. Record it:

```bash
python tools/video_checklist.py         # every link as a tick-list: site/video-checklist.md
python tools/set_video.py --course fde-400 --chapter 2 --id dQw4w9WgXcQ
python tools/make_site.py
python tools/set_video.py --report     # what is still unchosen
```

`video-checklist.md` is the working list: one line per video, grouped by course, with a box to
tick and a search link to open. `--csv` writes the same rows for a spreadsheet.

The chapter now shows a thumbnail; clicking it loads `youtube-nocookie.com` with autoplay. Until
then the card keeps the search link, and says so. Do not embed a video you have not watched.

## Cost and privacy

- No third-party request until the learner clicks a video: thumbnails come from
  `i.ytimg.com`, the player from `youtube-nocookie.com`.
- No analytics, no cookies, no fonts from a CDN. Nothing to consent to.

## Hosting

Any static host: GitHub Pages, Netlify, Cloudflare Pages. Copy the folder, run
`make_site.py --copy-pdfs` so `site/files/` holds the PDFs, and the site stops depending on the
repository layout. Total size is about 60 MB with the PDFs, 500 KB without.

## If you rebuild the front end

Read `data.js` once and you have the whole model:

```
programme   title, start, weeks, courses, written
terms[]     n, name, weeks, blurb, courses[] (codes)
courses[]   code, slug, title, short, lede, term, weeks, credits, pages, labs,
            chapters, videos, embedded, built,
            files{book,labs,exams,answers,pack} -> relative PDF path,
            parts[]  kicker, title, blurb,
              chapters[]  n, kicker, title,
                videos[]  title, search, video_id|null, note
```

Anything you add to a chapter belongs in `tools/make_site.py`, not in the HTML, so it survives
the next rebuild.
