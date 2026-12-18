#!/usr/bin/env python3
"""Build the FDE programme books as print-ready PDFs.

    python tools/build.py --course fde-100        # one course
    python tools/build.py --all                   # every manifest found
    python tools/build.py --course fde-100 --html # stop at HTML, for debugging

Pipeline: markdown -> HTML -> Chrome (DevTools protocol) -> PDF.
Three print passes are merged so the cover bleeds, front matter is unnumbered
and the body has real page numbers - the way a printed book is paginated.

The markdown dialect adds four blocks on top of standard Markdown:

    :::resources
    WATCH | CS50x Lecture 0 | https://... | what to look for
    READ  | MDN - How the web works | https://... |
    ::: 

    :::box watch "Watch this first"
    body markdown
    :::

    :::practice "Drill"
    1. numbered list
    :::

    :::figure assets/http.svg "The request lifecycle"
    :::
"""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import markdown
import requests
import websocket
from pypdf import PdfWriter

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
BUILD = ROOT / "build"
ASSETS = ROOT / "assets"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

PAGE_CSS = """
/* page setup - margins come from Chrome's printToPDF so the running
   header and footer can live in the margin area */
/* NB: never set `margin` here - a CSS @page margin overrides the API
   margins that Chrome needs in order to place the running head/footer */
@page { size: A4; }
html { background: #ffffff; }
body { background: #ffffff; padding: 0; }
body.bleed { padding: 0; overflow: hidden; }
"""

HEADER = '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7pt;color:#8a8478;' \
         'width:100%;padding:0 18mm;letter-spacing:.08em;text-transform:uppercase;">' \
         '<span style="float:right">{title}</span></div>'

FOOTER = '<div style="font-family:Georgia,serif;font-size:8.5pt;color:#4a4741;' \
         'width:100%;padding:0 18mm;text-align:center;">{page}</div>'


# --------------------------------------------------------------------------
# markdown dialect
# --------------------------------------------------------------------------

def _read_asset(src: str, base: Path) -> str:
    path = (base / src).resolve()
    if not path.exists():
        raise FileNotFoundError(f"missing asset: {path}")
    if path.suffix.lower() == ".svg":
        svg = path.read_text(encoding="utf-8")
        svg = re.sub(r"<\?xml[^>]*\?>", "", svg).strip()
        # let the surrounding CSS drive sizing
        svg = re.sub(r'(<svg[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
        svg = re.sub(r'(<svg[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
        return svg
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(path.read_bytes()).decode()
    return f'<img src="data:{mime};base64,{data}" alt="">'


def inline(text: str) -> str:
    """Render the inline markdown that appears inside blocks and standfirsts.

    These fragments are already inside HTML, so the Markdown processor never sees them;
    without this they print as literal backticks and asterisks.
    """
    # escape first: this fragment is spliced into HTML, and an unescaped <script>
    # or <T> would open an element and swallow the rest of the document
    parts: list[str] = []
    pos = 0
    for m in re.finditer(r"`([^`]+)`", text):
        parts.append(html_lib.escape(text[pos:m.start()], quote=False))
        parts.append(f"<code>{html_lib.escape(m.group(1), quote=False)}</code>")
        pos = m.end()
    parts.append(html_lib.escape(text[pos:], quote=False))
    out = "".join(parts)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", out)
    return out


def expand_blocks(text: str, base: Path) -> str:
    """Turn ::: blocks into HTML before Markdown runs."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    fig_no = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^:::(\w[\w-]*)\s*(.*)$", line)
        if not m:
            out.append(line)
            i += 1
            continue
        kind, arg = m.group(1), m.group(2).strip()
        body: list[str] = []
        i += 1
        while i < len(lines) and lines[i].strip() != ":::":
            body.append(lines[i])
            i += 1
        i += 1

        args = [a.strip().strip('"').strip("'") for a in re.findall(r'"[^"]*"|\S+', arg)]

        if kind == "resources":
            rows = []
            for ln in body:
                if not ln.strip() or "|" not in ln:
                    continue
                bits = [b.strip() for b in ln.split("|")]
                bits += [""] * (4 - len(bits))
                label, title, url, why = bits[:4]
                link = f'<a href="{url}">{inline(title)}</a>' if url else inline(title)
                tail = f' <span class="why">— {inline(why)}</span>' if why else ""
                rows.append(f'<li><span class="kind">{label}</span>{link}{tail}</li>')
            out.append('<div class="resources"><div class="label">Where to learn this</div>'
                       f'<ol>{"".join(rows)}</ol></div>')

        elif kind == "box":
            variant = args[0] if args else "plain"
            label = args[1] if len(args) > 1 else variant.title()
            inner = markdown.markdown("\n".join(body), extensions=["extra", "sane_lists"])
            out.append(f'<div class="box {variant}"><span class="label">{label}</span>'
                       f'{inner}</div>')

        elif kind == "practice":
            label = args[0] if args else "Practice"
            inner = markdown.markdown("\n".join(body), extensions=["extra", "sane_lists"])
            out.append(f'<div class="practice"><span class="label">{label}</span>'
                       f'{inner}</div>')

        elif kind == "figure":
            fig_no += 1
            src = args[0] if args else ""
            caption = args[1] if len(args) > 1 else ""
            if src:
                art = _read_asset(src, base)
            else:
                art = "\n".join(body)
            cap = f'<figcaption><b>Fig. {fig_no}</b>{caption}</figcaption>' if caption else ""
            out.append(f"<figure>{art}{cap}</figure>")

        elif kind == "checklist":
            items = [re.sub(r"^[-*]\s*", "", ln).strip() for ln in body if ln.strip()]
            # inline code and bold are common in checklists; render them rather than
            # printing literal backticks and asterisks on the page
            clean = [inline(item) for item in items]
            rows = "".join(f"<li>{entry}</li>" for entry in clean)
            out.append(f'<ul class="checklist">{rows}</ul>')

        elif kind == "terminal":
            rows = []
            for ln in body:
                esc = (ln.replace("&", "&amp;").replace("<", "&lt;")
                        .replace(">", "&gt;"))
                if esc.startswith("$ "):
                    rows.append(f'<span class="prompt">$</span> {esc[2:]}')
                elif esc.startswith("# "):
                    rows.append(f'<span class="comment"># {esc[2:]}</span>')
                else:
                    rows.append(esc)
            out.append(f'<div class="terminal">{"\n".join(rows)}</div>')

        elif kind == "pullquote":
            text = " ".join(body).strip() or " ".join(args)
            inner = markdown.markdown(text, extensions=["extra"])
            inner = re.sub(r"^<p>|</p>$", "", inner.strip())
            out.append(f'<div class="pullquote">{inner}</div>')

        elif kind == "newpage":
            out.append('<div class="newpage"></div>')

        else:
            raise ValueError(f"unknown block :::{kind}")

    return "\n".join(out)


def split_title(text: str) -> tuple[str | None, str | None, str]:
    """Pull the H1 and an optional standfirst blockquote off the top."""
    lines = text.splitlines()
    title = standfirst = None
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx < len(lines) and lines[idx].startswith("# "):
        title = lines[idx][2:].strip()
        idx += 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx < len(lines) and lines[idx].startswith(">"):
        standfirst = lines[idx].lstrip("> ").strip()
        idx += 1
    return title, standfirst, "\n".join(lines[idx:])


def number_headings(html: str, chapter_no: int) -> str:
    counter = {"n": 0}

    def repl(m: re.Match) -> str:
        counter["n"] += 1
        return (f'<h2><span class="num">{chapter_no}.{counter["n"]}</span> '
                f'{m.group(1)}</h2>')

    return re.sub(r"<h2>(.*?)</h2>", repl, html, flags=re.S)


def render_chapter(path: Path, kicker: str, chapter_no: int, title_override: str | None) -> str:
    raw = path.read_text(encoding="utf-8")
    title, standfirst, rest = split_title(raw)
    title = title_override or title or path.stem
    body = expand_blocks(rest, path.parent)
    html = markdown.markdown(
        body,
        extensions=["extra", "sane_lists", "smarty", "tables", "fenced_code"],
    )
    html = number_headings(html, chapter_no)
    # a standfirst is raw text lifted from under the title; it can carry a blockquote
    # marker and emphasis, which have to be rendered by hand
    clean = re.sub(r"^\s*>\s*", "", standfirst or "").strip()
    sf = f'<p class="standfirst">{inline(clean)}</p>' if clean else ""
    return (f'<section class="chapter">'
            f'<div class="chapter-head"><div class="kicker">{kicker}</div>'
            f'<h1 class="chapter">{title}</h1>{sf}</div>'
            f"{html}</section>")


# --------------------------------------------------------------------------
# front matter
# --------------------------------------------------------------------------

VOLUME_NAMES = {
    "book": "",
    "labs": "Lab manual",
    "exam": "Examination paper",
    "answers": "Answer book · marker's copy",
    "workbook": "Workbook",
}


def cover_html(meta: dict) -> str:
    volume = VOLUME_NAMES.get(meta.get("kind", "book"), "")
    vol = f'<div class="cover-volume">{volume}</div>' if volume else ""
    return f"""
<div class="cover">
  <div class="cover-top">
    <div class="cover-programme">{meta.get('programme', 'Certificate in Forward Deployed Engineering')}</div>
    <div class="cover-code">{meta['code']} · {meta.get('weeks', '')}</div>
    {vol}
    <h1>{meta['title']}</h1>
    <p class="lede">{meta.get('lede', '')}</p>
  </div>
  <div class="cover-students">{meta.get('motif', '')}</div>
  <div class="cover-bottom">
    <div class="cover-meta">
      <span class="row"><b>{meta.get('credits', '')}</b></span>
      <span class="row">{meta.get('term', '')}</span>
      <span class="row">{meta.get('author', '')}</span>
    </div>
    <div class="cover-mark">{meta.get('mark', 'FDE · Programme')}</div>
  </div>
</div>"""


def colophon_html(meta: dict, toc: list[tuple[str, str, str]]) -> str:
    toc_rows = []
    for kind, num, title in toc:
        if kind == "part":
            toc_rows.append(f'<li class="part">{title}</li>')
        else:
            toc_rows.append(f'<li><span class="num">{num}</span>'
                            f'<span class="t">{title}</span></li>')
    toc_block = ""
    if toc:
        toc_block = f'<div class="toc"><h1>Contents</h1><ol>{"".join(toc_rows)}</ol></div>'
    return f"""
<div class="colophon">
  <h2>About this book</h2>
  <p><b>{meta['code']} — {meta['title']}</b>{', ' + VOLUME_NAMES[meta['kind']].lower() if meta.get('kind', 'book') in VOLUME_NAMES and VOLUME_NAMES[meta['kind']] else ''}. {meta.get('about', '')}</p>
  <p class="small">{meta.get('credits', '')} · {meta.get('weeks', '')} · {meta.get('term', '')}</p>
  <p class="small">Written by {meta.get('author', 'the programme author')}. Typeset in Georgia and
  Consolas. Diagrams drawn as vectors. Built from Markdown with
  <code>tools/build.py</code>, so every page here can be regenerated.</p>
  <p class="small">This book is one of {meta.get('shelf', '24')} in the FDE programme. It is designed to be
  read on paper: the margins are wide enough for notes, and every week ends with the exact
  free resources to watch or read.</p>
  <div class="licence">
    <h2>Licence</h2>
    <p class="small"><b>CC BY-NC-SA 4.0.</b> You may copy, print, share and adapt this book for
    non-commercial purposes, as long as you credit the author and keep the same licence on
    anything you build from it. You may not sell it. Full text: creativecommons.org/licenses/by-nc-sa/4.0</p>
  </div>
</div>
{toc_block}"""


# --------------------------------------------------------------------------
# chrome printing
# --------------------------------------------------------------------------

def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    found = shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")
    if found:
        return found
    raise SystemExit("Chrome not found — install Chrome or edit CHROME_CANDIDATES")


class Chrome:
    def __init__(self) -> None:
        self.port = self._free_port()
        self.profile = tempfile.mkdtemp(prefix="fde-chrome-")
        self.proc = subprocess.Popen(
            [
                find_chrome(),
                "--headless=new",
                f"--remote-debugging-port={self.port}",
                f"--user-data-dir={self.profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self._wait()

    @staticmethod
    def _free_port() -> int:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]

    def _wait(self, timeout: float = 30.0) -> None:
        end = time.time() + timeout
        while time.time() < end:
            try:
                requests.get(f"http://127.0.0.1:{self.port}/json/version", timeout=0.5)
                return
            except requests.RequestException:
                time.sleep(0.25)
        raise SystemExit("Chrome did not start")

    def _tab(self) -> str:
        r = requests.put(f"http://127.0.0.1:{self.port}/json/new?about:blank", timeout=5)
        if r.status_code >= 400:
            r = requests.get(f"http://127.0.0.1:{self.port}/json/new?about:blank", timeout=5)
        return r.json()["webSocketDebuggerUrl"]

    def pdf(self, url: str, out: Path, *, margins: bool, footer: str | None,
            header: str | None, outline: bool) -> None:
        ws = websocket.create_connection(self._tab(), timeout=90)
        msg_id = 0

        def send(method: str, params: dict | None = None) -> dict:
            nonlocal msg_id
            msg_id += 1
            ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
            while True:
                data = json.loads(ws.recv())
                if data.get("id") == msg_id:
                    if "error" in data:
                        raise RuntimeError(f"{method}: {data['error']}")
                    return data.get("result", {})

        send("Page.enable")
        send("Page.navigate", {"url": url})
        # wait for load, then fonts, then a beat for layout
        deadline = time.time() + 60
        while time.time() < deadline:
            try:
                ready = send("Runtime.evaluate", {
                    "expression": "document.readyState", "returnByValue": True})
                if ready["result"].get("value") == "complete":
                    break
            except RuntimeError:
                pass
            time.sleep(0.2)
        send("Runtime.evaluate", {"expression": "document.fonts.ready.then(()=>1)",
                                  "awaitPromise": True, "returnByValue": True})
        time.sleep(0.4)

        mm = 1 / 25.4
        params = {
            "printBackground": True,
            "paperWidth": 210 * mm,
            "paperHeight": 297 * mm,
            "marginTop": (20 * mm) if margins else 0,
            "marginBottom": (22 * mm) if margins else 0,
            "marginLeft": (18 * mm) if margins else 0,
            "marginRight": (18 * mm) if margins else 0,
            "preferCSSPageSize": False,
            "displayHeaderFooter": bool(footer or header),
            "headerTemplate": header or "<div></div>",
            "footerTemplate": footer or "<div></div>",
            "generateDocumentOutline": outline,
        }
        result = send("Page.printToPDF", params)
        out.write_bytes(base64.b64decode(result["data"]))
        ws.close()


# --------------------------------------------------------------------------
# build one book
# --------------------------------------------------------------------------

def build_book(manifest_path: Path, chrome: Chrome, keep_html: bool) -> Path:
    meta = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent
    css = (TOOLS / "theme.css").read_text(encoding="utf-8")

    chapters: list[str] = []
    toc: list[tuple[str, str, str]] = []
    n = 0


    for part in meta.get("parts", []):
        if part.get("title"):
            toc.append(("part", "", part["title"]))
            blurb = f'<p class="blurb">{part.get("blurb", "")}</p>' if part.get("blurb") else ""
            chapters.append(
                f'<div class="part-divider"><div class="kicker">{part.get("kicker", "")}</div>'
                f'<h1>{part["title"]}</h1>{blurb}</div>'
            )
        for ch in part.get("chapters", []):
            n += 1
            path = base / ch["file"]
            title = ch.get("title")
            if not title:
                raw = path.read_text(encoding="utf-8")
                title = split_title(raw)[0] or path.stem
            toc.append(("chapter", f"{n:02d}", ch.get("toc", title)))
            chapters.append(render_chapter(path, ch.get("kicker", ""), n, ch.get("title")))

    def page(body_html: str, cls: str = "") -> str:
        return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{meta['code']} — {meta['title']}</title>
<style>{css}{PAGE_CSS}</style></head>
<body class="{cls}">{body_html}</body></html>"""

    workdir = BUILD / meta["code"].lower() / "_html"
    workdir.mkdir(parents=True, exist_ok=True)

    files = {
        "cover": workdir / "cover.html",
        "front": workdir / "front.html",
        "body": workdir / "body.html",
    }
    files["cover"].write_text(page(cover_html(meta), "bleed"), encoding="utf-8")
    # a one-chapter volume (an exam paper) does not need a contents page
    files["front"].write_text(page(colophon_html(meta, toc if n > 1 else [])), encoding="utf-8")
    files["body"].write_text(page("".join(chapters)), encoding="utf-8")

    out_dir = BUILD / meta["code"].lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    specs = [
        ("cover", "cover.pdf", dict(margins=False, footer=None, header=None, outline=False)),
        ("front", "front.pdf", dict(margins=True, footer=None, header=None, outline=False)),
        ("body", "body.pdf", dict(
            margins=True,
            footer=FOOTER.format(page='<span class="pageNumber"></span>'),
            header=HEADER.format(title=f"{meta['code']} · {meta.get('short', meta['title'])}"),
            outline=True,
        )),
    ]
    for key, name, opts in specs:
        target = workdir / name
        chrome.pdf(files[key].as_uri(), target, **opts)
        parts.append(target)
        print(f"    {name:<10} {target.stat().st_size / 1024:6.0f} KB")

    final = out_dir / f"{meta['code']}-{meta.get('slug', 'book')}.pdf"
    writer = PdfWriter()
    for p in parts:
        writer.append(str(p))
    writer.add_metadata({
        "/Title": f"{meta['code']} — {meta['title']}",
        "/Author": meta.get("author", ""),
        "/Subject": meta.get("lede", ""),
        "/Keywords": "FDE, forward deployed engineering, curriculum",
        "/Creator": "tools/build.py",
    })
    with final.open("wb") as fh:
        writer.write(fh)
    print(f"    -> {final.relative_to(ROOT)}  ({len(writer.pages)} pages)")

    if not keep_html:
        for f in files.values():
            f.unlink(missing_ok=True)
        try:
            workdir.rmdir()
        except OSError:
            pass
    return final


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", help="course folder prefix, e.g. fde-100")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--html", action="store_true", help="keep intermediate HTML")
    args = ap.parse_args()

    BUILD.mkdir(exist_ok=True)
    manifests = sorted(
        m for vol in ("book", "labs", "exam", "exams", "answers", "workbook")
        for m in (ROOT / "courses").glob(f"*/{vol}/manifest*.json")
    )
    if args.course:
        manifests = [m for m in manifests if args.course.lower() in str(m).lower()]
    if not manifests:
        print("no manifests found under courses/*/{book,labs,exam}/{manifest.json}")
        return 1

    chrome = Chrome()
    try:
        for m in manifests:
            print(f"  building {m.relative_to(ROOT)}")
            build_book(m, chrome, args.html)
    finally:
        chrome.proc.terminate()
        shutil.rmtree(chrome.profile, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
