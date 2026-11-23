"""Render anatomy-of-a-false-positive.md into the site's article page.

    python3 adia/_src/build.py        (needs markdown-it-py)

This folder starts with an underscore, so GitHub Pages does not publish it; the page it
writes is adia/anatomy-of-a-false-positive/index.html.
"""
import html, os, re
from markdown_it import MarkdownIt

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "anatomy-of-a-false-positive.md")
OUT = os.path.join(HERE, "..", "anatomy-of-a-false-positive", "index.html")
BYLINE = ["10,000 training series", "1,728 features", "~30 feature candidates",
          "28 submissions", "1 retracted headline", "2 structural reversals"]

lines = open(SRC, encoding="utf-8").read().split("\n")
# the export's first lines are: eyebrow, title, lede, a run-together byline
i_title = next(i for i, l in enumerate(lines) if l.startswith("# "))
title = lines[i_title][2:].strip()
eyebrow = next(l for l in lines[:i_title] if l.strip()).strip()
rest = lines[i_title + 1:]
i_by = next(i for i, l in enumerate(rest) if l.startswith("10,000 training series"))
lede_md = "\n".join(rest[:i_by]).strip()
body_md = "\n".join(rest[i_by + 1:])

md = MarkdownIt("commonmark", {"html": False}).enable("table")
lede = md.renderInline(lede_md)

# "label**value**note" lines (the export ran the three cells together, and CommonMark does not
# read ** as emphasis when it is glued to a digit) become rows of a small ledger
ROW = re.compile(r"^([^*|#>\s][^*|]{0,60}?[^*|\s])\*\*([^*]{1,14})\*\*([^*]*)$")
rows = []
def _mark(line):
    m = ROW.match(line)
    if not m:
        return line
    rows.append(m.groups())
    return f"@@ROW{len(rows) - 1}@@"
body = md.render("\n".join(_mark(l) for l in body_md.split("\n")))
def _row(m):
    k, v, n = (md.renderInline(x.strip()) for x in rows[int(m.group(1))])
    return f'<div class="row"><span class="k">{k}</span><b>{v}</b><span class="n">{n}</span></div>'
body = re.sub(r"<p>@@ROW(\d+)@@</p>", _row, body)
body = re.sub(r"((?:<div class=\"row\">.*?</div>\n?)+)", r'<div class="rows">\1</div>\n', body)

# section labels: a short one-line paragraph sitting directly above a heading
body = re.sub(r"<p>([^<\n]{1,32})</p>\n(?=<h2>)", r'<p class="eyebrow">\1</p>\n', body)

# headings get ids, and feed the contents list
toc = []
def _h2(m):
    text = re.sub(r"<[^>]+>", "", m.group(1))
    slug = re.sub(r"[^a-z0-9]+", "-", html.unescape(text).lower()).strip("-")[:60].strip("-")
    toc.append((slug, m.group(1)))
    return f'<h2 id="{slug}">{m.group(1)}</h2>'
body = re.sub(r"<h2>(.*?)</h2>", _h2, body)

body = body.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")

# the paragraph directly under a table is its caption, except where the text simply carries on
NOT_CAPTION = ("Yet a discriminator",)
def _cap(m):
    return m.group(1) + ("<p>" if m.group(2).startswith(NOT_CAPTION) else '<p class="cap">') + m.group(2)
body = re.sub(r"(</table></div>\n)<p>(.{0,40})", _cap, body)

toc_html = "\n".join(f'      <li><a href="#{s}">{t}</a></li>' for s, t in toc)
chips = "".join(f"<li>{html.escape(c)}</li>" for c in BYLINE)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · Harshveer Singh</title>
<meta name="description" content="Notes from the ADIA Lab Structural Break Challenge (Real-Time Edition): thirty feature candidates, one significant result that was noise, and what the instrument could and could not resolve.">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="ADIA Lab Structural Break Challenge · Real-Time Edition — a lab notebook of what failed and why.">
<meta property="og:url" content="https://llstringll.github.io/adia/anatomy-of-a-false-positive/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root{--bg:#f6f5f1;--fg:#14161a;--muted:#6b6f76;--line:#e4e2dc;--accent:#1f6f4a;--card:#fff}
  @media (prefers-color-scheme: dark){
    :root{--bg:#0d0f12;--fg:#e9eaec;--muted:#8a8f98;--line:#23272e;--accent:#5fd49a;--card:#15181d}
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
  @media (prefers-reduced-motion: reduce){html{scroll-behavior:auto}}
  body{background:var(--bg);color:var(--fg);font:16px/1.7 Inter,system-ui,sans-serif;padding:0 16px}
  main{max-width:720px;margin:0 auto;padding:40px 0 48px}
  .mono{font-family:'JetBrains Mono',monospace}
  a{color:var(--fg);text-decoration:underline;text-decoration-color:var(--accent);text-underline-offset:3px}
  a:hover{color:var(--accent)}
  .top{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font:13px 'JetBrains Mono',monospace;margin-bottom:56px}
  .top a{color:var(--muted);text-decoration:none}
  .top a:hover{color:var(--accent)}
  .prompt{color:var(--accent);font-size:13px}
  .prompt::after{content:"▍";animation:b 1s steps(1) infinite;margin-left:2px}
  @keyframes b{50%{opacity:0}}
  @media (prefers-reduced-motion: reduce){.prompt::after{animation:none}}
  .eyebrow{font:600 12px 'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
  h1{font-size:clamp(32px,7vw,46px);font-weight:600;letter-spacing:-.02em;line-height:1.12;margin:10px 0 18px;text-wrap:balance}
  .lede{font-size:18px;line-height:1.6;color:var(--fg)}
  ul.chips{list-style:none;display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0}
  ul.chips li{padding:5px 12px;border:1px solid var(--line);border-radius:999px;font:12px 'JetBrains Mono',monospace;background:var(--card);color:var(--muted)}
  .note{margin-top:28px;border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--card);border-radius:0 12px 12px 0;padding:14px 18px;font-size:14.5px;line-height:1.6}
  .note b{font-weight:600}
  details.toc{margin-top:28px;border:1px solid var(--line);border-radius:12px;background:var(--card)}
  details.toc summary{cursor:pointer;padding:12px 18px;font:13px 'JetBrains Mono',monospace;color:var(--muted);list-style:none}
  details.toc summary::-webkit-details-marker{display:none}
  details.toc summary::before{content:"+ ";color:var(--accent)}
  details.toc[open] summary::before{content:"- "}
  details.toc ol{padding:0 18px 14px 40px;font-size:14px;line-height:1.5}
  details.toc li{margin:6px 0;color:var(--muted)}
  details.toc a{text-decoration:none}
  article{margin-top:8px}
  article .eyebrow{margin-top:64px;color:var(--accent)}
  article h2{font-size:24px;font-weight:600;letter-spacing:-.015em;line-height:1.25;margin:8px 0 16px;text-wrap:balance;scroll-margin-top:20px}
  article p{margin-top:14px}
  article ul,article ol{margin:14px 0 0 22px}
  article li{margin-top:6px}
  article strong{font-weight:600}
  code{font:.86em 'JetBrains Mono',monospace;background:var(--card);border:1px solid var(--line);border-radius:5px;padding:1px 5px}
  blockquote{margin-top:20px;border-left:3px solid var(--accent);background:var(--card);border-radius:0 12px 12px 0;padding:14px 18px}
  blockquote p{margin-top:0}
  .tbl{margin-top:18px;overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
  table{border-collapse:collapse;width:100%;font-size:13.5px;line-height:1.45;font-variant-numeric:tabular-nums}
  th,td{text-align:left;padding:9px 14px;border-bottom:1px solid var(--line);vertical-align:top}
  th{font:600 11px 'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);white-space:nowrap}
  tbody tr:last-child td{border-bottom:none}
  article p.cap{font-size:13.5px;line-height:1.55;color:var(--muted);margin-top:10px}
  .rows{margin-top:18px;border:1px solid var(--line);border-radius:12px;background:var(--card);overflow:hidden}
  .row{display:grid;grid-template-columns:minmax(120px,1fr) 76px 1.4fr;gap:14px;align-items:baseline;padding:10px 16px;border-bottom:1px solid var(--line)}
  .row:last-child{border-bottom:none}
  .row .k{font:12.5px 'JetBrains Mono',monospace;color:var(--muted)}
  .row b{font:600 15px 'JetBrains Mono',monospace;text-align:right;font-variant-numeric:tabular-nums}
  .row .n{font-size:13.5px;color:var(--muted)}
  @media (max-width:560px){.row{grid-template-columns:1fr 70px}.row .n{grid-column:1/-1}}
  footer{margin-top:64px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font:12px 'JetBrains Mono',monospace;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
  footer a{color:var(--muted)}
</style>
</head>
<body>
<main>
  <nav class="top"><a href="/">&larr; harshveer singh</a><a href="/adia/adia-poster-harshveer.pdf" target="_blank" rel="noopener">poster (pdf) &nearr;</a></nav>

  <p class="prompt mono">&gt; cat anatomy-of-a-false-positive.md</p>
  <p class="eyebrow" style="margin-top:22px">__EYEBROW__</p>
  <h1>__TITLE__</h1>
  <p class="lede">__LEDE__</p>
  <ul class="chips">__CHIPS__</ul>

  <p class="note"><b>Where this sits.</b> Written through 22 September 2026, nine days before the deadline. It covers the first month: one wide feature bank, the measuring instrument, and everything that failed against it. The final week replaced the single model described here with a handful of separately trained ones, each testing the live stream against a model of the series&rsquo; own history, and finished at <b>65.31%</b> on the private board &mdash; <b>rank 36 of ~1,690, top 2%</b>. That part is on <a href="/adia/adia-poster-harshveer.pdf" target="_blank" rel="noopener">the poster</a>.</p>

  <details class="toc">
    <summary>contents &middot; __NSEC__ sections</summary>
    <ol>
__TOC__
    </ol>
  </details>

  <article>
__BODY__
  </article>

  <footer><span>&copy; 2026 Harshveer Singh</span><span><a href="https://github.com/llStringll/llstringll.github.io/blob/master/adia/_src/anatomy-of-a-false-positive.md" target="_blank" rel="noopener">markdown source</a> &middot; <a href="/">home</a></span></footer>
</main>
</body>
</html>
"""
page = (PAGE.replace("__TITLE__", html.escape(title)).replace("__EYEBROW__", html.escape(eyebrow))
        .replace("__LEDE__", lede).replace("__CHIPS__", chips).replace("__NSEC__", str(len(toc)))
        .replace("__TOC__", toc_html).replace("__BODY__", body))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(page)
n_rows = body.count('class="row"'); n_eye = body.count('class="eyebrow"')
print(f"wrote {os.path.relpath(OUT)}  sections={len(toc)}  tables={body.count('<table>')}  "
      f"ledger rows={n_rows}  eyebrows={n_eye}  bytes={len(page.encode())}")
