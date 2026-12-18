# Ship one small thing, publicly

> Six weeks of reading changes nothing. One URL with your name on it changes how you see yourself. This week you publish.

## What you are shipping

A single page, on the public internet, at a URL you can send to someone. It contains:

- What an FDE is, in your own words — three paragraphs, no copying.
- The loop diagram from week 1, drawn by hand or redrawn in SVG.
- Your `SETUP.md`, rendered as a page.
- Three job postings you found in week 1, with the requirements you cannot yet meet highlighted.
- A line saying what you are doing for the next two years and when it ends.

That is it. No framework, no JavaScript, no build step. Twenty lines of HTML and about forty lines of CSS, plus GitHub Pages to serve it. If you can read a file and push a folder, you can do this — which is exactly the point.

:::box plain "Why publish at all"
Not for an audience. For three concrete reasons: a public URL forces you to finish; it is the first item in a portfolio that will be judged in 2029; and deploying to a place you do not control is the smallest possible rehearsal for the job. The first time you deploy something, it will break in a way you did not predict. Better that it happens now, with a static page, than in week 100 with a customer watching.
:::

## The smallest possible deployment

:::terminal
$ mkdir -p site && cd site
$ git init
$ printf '<h1>Hello, I am learning to be an FDE</h1>' > index.html
$ git add index.html
$ git commit -m "Add first page"
$ git branch -M main
$ git remote add origin https://github.com/YOURNAME/site.git
$ git push -u origin main
:::

Then, on GitHub: **Settings → Pages → Source: Deploy from a branch → main / root → Save.** Wait two minutes. Your page is at `https://YOURNAME.github.io/site/`.

If it 404s, in order of likelihood: the branch is `master` not `main`; Pages was enabled before any commit existed; the file is named `Index.html` (capital I) and Linux is case-sensitive; or you pushed to a different repository than the one you enabled.

## Building the page properly

Write the HTML by hand. It will feel tedious for about an hour and then it will stop being magic, which is the actual goal — FDE-101 assumes you can read a page's source and this is where that starts.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Field notes — becoming an FDE</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header>
    <p class="kicker">Field notes</p>
    <h1>Becoming a forward deployed engineer</h1>
    <p class="lede">122 weeks, 12 hours a week, starting 23 November 2026.</p>
  </header>
  <main>
    <section>
      <h2>What an FDE does</h2>
      <p>Three paragraphs, your words.</p>
    </section>
    <section>
      <h2>Where I am</h2>
      <ul>
        <li>Week 6 of 122</li>
        <li>Course: FDE-100, 3 credits</li>
      </ul>
    </section>
  </main>
</body>
</html>
```

:::box warn "Two rules for this page"
**No lorem ipsum.** Every sentence is yours. **No screenshots of other people's diagrams.** Redraw the loop yourself, even badly — a bad drawing you made is worth more than a perfect one you copied, and the rubric says so explicitly.
:::

## What "done" means

A deployment is done when a stranger can check it without asking you anything.

:::checklist
- The URL loads on a phone, not just your laptop.
- Every link works. Run `linkcheck` from FDE-110 later; for now, click them.
- The page says who you are and what you are doing.
- The diagram is yours and legible at phone size.
- Someone who is not technical can read it and understand the first paragraph.
- The repo is public and has at least six commits with real messages.
:::

:::pullquote "The gap between people who learn to code and people who get hired is usually one public URL."
:::

:::practice "P1 — the week 6 deliverable"
Submit in `work/FDE-100/P1/`:

1. `index.html` and `style.css` exactly as deployed.
2. `URL.txt` — one line, the live link.
3. `NOTES.md` — what broke during deployment, how you found it, and what you would do differently next time.

Rubric (15 points): deployed and working (6) · content is yours and accurate (4) · diagram is original and legible (3) · notes honestly describe a failure (2). A page that never broke usually means the notes are invented, and that costs the two points.
:::

:::resources
READ | MDN — "Getting started with HTML" | https://developer.mozilla.org/en-US/docs/Learn/HTML/Introduction_to_HTML/Getting_started | the only HTML you need this week
READ | GitHub Docs — "Publishing with GitHub Pages" | https://docs.github.com/en/pages/getting-started-with-github-pages | follow the "quickstart", ignore the Jekyll sections
WATCH | Kevin Powell — "CSS for beginners" | https://www.youtube.com/results?search_query=kevin+powell+css+beginners | pick any 30-minute intro; do not binge
:::
