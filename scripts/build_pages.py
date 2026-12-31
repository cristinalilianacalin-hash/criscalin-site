#!/usr/bin/env python3
"""Build one search-friendly page per video, the /videos/ index and sitemap.xml.

Reads videos.json (kept fresh by scripts/update_videos.py). No network, no API key.
Runs daily from .github/workflows/update-videos.yml, right after the video sync.
Each page carries the video title, its YouTube description as text (Google reads text,
not video), VideoObject structured data and links to the other videos.
"""
import html, json, re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://criscalin.com"
CF = '<!-- stats: cookie-free -->\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "c01041851cc2448a9f8bbe94a2256791"}\'></script>'
ID_RE = re.compile(r"^[\w-]{6,20}$")
URL_RE = re.compile(r"https?://[^\s<>\"']+")
FALLBACK = ("A short, practical idea about people at work by Cris Calin: 20 years of leading "
            "teams and delivery across Europe, the US and Asia. Better than yesterday.")

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="Cris Calin">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Great+Vibes&family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
<style>
.vp{{max-width:880px;margin:0 auto;padding:40px var(--pad,22px) 70px}}
.vp-nav{{display:flex;gap:18px;flex-wrap:wrap;margin-bottom:28px;font-weight:600}}
.vp-nav a{{color:inherit}}
.vp h1{{font-size:clamp(32px,5vw,54px);font-weight:850;line-height:1.05;font-variation-settings:"wdth" 75}}
.vp-meta{{opacity:.7;margin:10px 0 24px}}
.vp-frame{{position:relative;width:100%;max-width:{fw};aspect-ratio:{ar};background:#000;border-radius:14px;overflow:hidden;margin:0 auto 26px}}
.vp-frame iframe{{position:absolute;inset:0;width:100%;height:100%;border:0}}
.vp-text{{font-family:var(--serif,Georgia,serif);font-size:19px;line-height:1.55}}
.vp-text p{{margin:0 0 14px;overflow-wrap:anywhere}}
.vp-cta{{display:flex;gap:12px;flex-wrap:wrap;margin:28px 0}}
.vp-list{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:18px}}
.vp-list a{{color:inherit;text-decoration:none;display:block}}
.vp-list img{{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px}}
.vp-list span{{display:block;margin-top:8px;font-weight:600;line-height:1.25}}
.vp-wide{{max-width:1120px}}
.vp-split{{display:grid;grid-template-columns:minmax(0,400px) minmax(0,1fr);gap:44px;align-items:start}}
.vp-split>div:first-child{{position:sticky;top:84px}}.vp-split .vp-frame{{margin:0}}.vp-side>*:first-child{{margin-top:0}}
@media(max-width:860px){{.vp-split>div:first-child{{position:static}}.vp-split{{grid-template-columns:1fr;gap:24px}}.vp-split .vp-frame{{max-width:420px;margin:0 auto}}}}
.idea{{margin:6px 0 26px;padding:6px 0 6px 22px;border-left:1px solid #c9a24a;position:relative}}
.idea::before{{content:"";position:absolute;left:-4px;top:12px;width:7px;height:7px;background:#c9a24a;transform:rotate(45deg)}}
.idl{{display:block;font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:#c9a24a;margin-bottom:8px}}
.idea p{{margin:0;font-family:var(--serif,Georgia,serif);font-style:italic;font-size:clamp(21px,2.6vw,27px);line-height:1.32;color:#f6e3a1}}
.gbtn{{display:inline-flex;text-decoration:none;font-weight:600;font-size:13.5px;letter-spacing:.09em;text-transform:uppercase;padding:11px 22px;border-radius:999px;color:#f6e3a1;border:1px solid #c9a24a;transition:background-color .2s,color .2s,box-shadow .2s}}
.gbtn:hover,.gbtn:focus-visible{{background:linear-gradient(115deg,#c9a24a,#f6e3a1);color:#121211;box-shadow:0 0 22px rgba(201,162,74,.35)}}
.news-card{{margin:34px 0;padding:26px 28px;border-radius:18px;border:1px solid transparent;background:linear-gradient(#141412,#0d0d0c) padding-box,linear-gradient(160deg,#f6e3a1,#c9a24a 45%,rgba(201,162,74,.15)) border-box}}
.news-card h2{{margin:0 0 8px;font-size:24px}}.news-card p{{margin:0 0 16px;opacity:.85}}
.vp-books .bk{{grid-template-columns:1fr}}.vp-books .bk li:nth-child(n){{margin-top:0}}
.vp-cta{{margin:22px 0}}
.bk{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:34px 28px;align-items:start}}
.bk li{{--g1:#f6e3a1;--g2:#c9a24a;--g3:#8a6a25;position:relative;isolation:isolate;display:flex;flex-direction:column;justify-content:space-between;gap:22px;min-height:300px;padding:62px 30px 40px;border-radius:190px 190px 22px 22px;border:1px solid transparent;background:linear-gradient(#141412,#0d0d0c) padding-box,linear-gradient(180deg,var(--g1),var(--g2) 45%,rgba(201,162,74,.12)) border-box;color:var(--paper);transition:transform .3s ease,box-shadow .3s ease}}
@keyframes bkglow{{0%,100%{{box-shadow:0 0 0 rgba(201,162,74,0)}}50%{{box-shadow:0 0 34px rgba(201,162,74,.16)}}}}
.bk li{{animation:bkglow 7s ease-in-out infinite}}
.bk li:nth-child(3n+2){{margin-top:46px;animation-delay:-2s}}.bk li:nth-child(3n+3){{margin-top:18px;animation-delay:-4s}}
.bk li:hover{{transform:translateY(-4px);box-shadow:0 14px 34px rgba(0,0,0,.55),0 0 0 1px rgba(201,162,74,.25)}}
.bk .fl{{position:absolute;width:62px;height:62px;color:var(--g2);fill:none;stroke:currentColor;stroke-width:1;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0;opacity:.85;pointer-events:none}}
.bk .fl.a1{{bottom:8px;left:8px;transform:rotate(-90deg)}}.bk .fl.a2{{right:8px;bottom:8px;transform:rotate(180deg)}}
.bk li:hover .fl{{animation:bkdraw 1.6s ease both;color:var(--g1)}}
@keyframes bkdraw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
.bk .note{{margin:0;font-family:"Great Vibes","Segoe Script",cursive;font-size:36px;line-height:1.05;color:var(--g1);max-width:11em;text-align:center;align-self:center;padding-top:0}}
.bk .orn{{display:block;height:1px;margin:0 auto 18px;width:70%;background:linear-gradient(90deg,transparent,var(--g2),transparent);position:relative}}
.bk .orn::after{{content:"";position:absolute;left:50%;top:-3px;width:6px;height:6px;background:var(--g2);transform:translateX(-50%) rotate(45deg)}}
.bk .t{{text-align:center}}
.bk .t strong{{display:block;font-weight:700;font-size:20px;line-height:1.2;letter-spacing:.01em}}
.bk .a{{display:block;opacity:.6;font-size:14px;margin-top:3px;letter-spacing:.03em}}
.bk .act{{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:18px;flex-wrap:wrap}}
.bk-cta{{display:inline-flex;align-items:center;text-decoration:none;font-weight:600;font-size:13.5px;letter-spacing:.09em;text-transform:uppercase;padding:11px 22px;border-radius:999px;white-space:nowrap;color:var(--g1);border:1px solid var(--g2);transition:background-color .2s,color .2s,box-shadow .2s}}
.bk-cta:hover,.bk-cta:focus-visible{{background:linear-gradient(115deg,var(--g2),var(--g1));color:#121211;box-shadow:0 0 22px rgba(201,162,74,.35)}}
.bk-cta.vid{{border:0;padding:11px 4px;color:var(--paper);opacity:.8;letter-spacing:.05em;text-transform:none;font-size:14px;font-weight:500;background:none;box-shadow:none;border-bottom:1px solid rgba(201,162,74,.5);border-radius:0}}
.bk-cta.vid:hover,.bk-cta.vid:focus-visible{{opacity:1;color:var(--g1);background:none;box-shadow:none;border-bottom-color:var(--g1)}}
.vp-books{{background:#0e0e0e!important;color:var(--paper)!important}}
.vp-books h2,.vp-books p{{color:var(--paper)}}
@media(max-width:720px){{.bk li,.bk li:nth-child(n){{margin-top:0}}}}
@media(max-width:520px){{.bk{{grid-template-columns:1fr}}}}
@media(prefers-reduced-motion:reduce){{.bk li,.bk li:hover .fl{{animation:none!important}}.bk li{{transition:none}}}}
.vp h2{{font-size:28px;margin:44px 0 16px}}
</style>
<script type="application/ld+json">{ld}</script>
{cf}
</head>
<body>
<header class="top">
  <a class="brand" href="/" aria-label="Cris Calin, home">Cris Calin<span aria-hidden="true">.</span></a>
  <nav aria-label="Main">
    <ul>
      <li><a href="/#why">Why</a></li>
      <li><a href="/videos/">Videos</a></li>
      <li><a href="/books/">Books to grow</a></li>
      <li><a href="/#meantering">Mean-tering™</a></li>
      <li><a href="/#contact">Contact</a></li>
    </ul>
  </nav>
</header>
<main class="vp">
"""
FOOT = """</main>
<footer class="foot">
  <img class="foot-sig" src="/img/signature-white.png" alt="Cris Calin" width="300" height="79" loading="lazy">
  <p class="small">&copy; {year} Cris Calin. No cookies, no ad trackers. Only anonymous visit counts.</p>
</footer>
</body>
</html>
"""


NEWS = ('<aside class="news-card"><h2>One small step a week, in your inbox.</h2>'
        '<p>Get the free guide <em>Calm before you answer: 7 small steps for the hard moments at work</em>. One short email a week. Unsubscribe anytime.</p>'
        '<a class="gbtn" href="https://criscalin.beehiiv.com/subscribe" rel="noopener">Get the free guide</a></aside>')


def esc(s):
    return html.escape(s or "", quote=True)


def short_desc(text, n=155):
    t = re.sub(r"\s+", " ", URL_RE.sub("", text or "")).strip()
    t = re.sub(r"#\w+", "", t).strip() or FALLBACK
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


IDEAS = json.loads((ROOT / "ideas.json").read_text(encoding="utf-8")) if (ROOT / "ideas.json").exists() else {}


def main_idea(v):
    if v["id"] in IDEAS:
        return IDEAS[v["id"]]
    first = re.split(r"\n\s*\n", (v.get("description") or "").strip())[0]
    first = re.sub(r"\s+", " ", URL_RE.sub("", first)).strip()
    m = re.match(r"(.+?[.!?])(\s|$)", first)
    sent = (m.group(1) if m else first).strip()
    return sent if sent and not sent.endswith(":") else ""


def paragraphs(text):
    out = []
    for block in re.split(r"\n\s*\n", (text or "").strip()):
        lines = []
        for line in block.splitlines():
            parts, last = [], 0
            for m in URL_RE.finditer(line):
                parts.append(esc(line[last:m.start()]))
                u = m.group(0).rstrip(".,);")
                parts.append(f'<a href="{esc(u)}" rel="nofollow noopener">{esc(u)}</a>')
                parts.append(esc(m.group(0)[len(u):]))
                last = m.end()
            parts.append(esc(line[last:]))
            lines.append("".join(parts))
        if any(l.strip() for l in lines):
            out.append("<p>" + "<br>".join(lines) + "</p>")
    return "\n".join(out) or f"<p>{esc(FALLBACK)}</p>"


def load_books():
    f = ROOT / "books.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"tag": "", "books": {}, "videos": {}}


BOOKS = load_books()
DISCLOSE = "As an Amazon Associate I earn from qualifying purchases."


def amazon_url(key):
    b = BOOKS["books"][key]
    return f"https://www.amazon.com/dp/{b['asin']}?tag={BOOKS['tag']}"


FL = ('<svg class="fl a{n}" viewBox="0 0 60 60" aria-hidden="true"><use href="#flourish"/></svg>')
SVGDEF = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="flourish" viewBox="0 0 60 60">'
          '<path pathLength="1" d="M2 58V24C2 11 11 2 24 2H58"/>'
          '<path pathLength="1" d="M9 58V28C9 18 18 9 28 9H58" opacity=".55"/>'
          '<path pathLength="1" d="M16 16c7-1 12 3 12 8s-6 8-10 5-1-8 3-7"/>'
          '<path pathLength="1" d="M34 4c3 3 3 7 0 10M4 34c3 3 7 3 10 0"/></symbol></svg>')


def book_row(key, vid=None):
    b = BOOKS["books"][key]
    note = b.get("note") or "Get the book"
    watch = (f'<a class="bk-cta vid" href="/videos/{vid}/">&#9654;&nbsp; Hear why I picked it</a>' if vid else "")
    return (f'<li>{FL.format(n=1)}{FL.format(n=2)}<p class="note">{esc(note)}</p><div><i class="orn"></i><div class="t"><strong>{esc(b["title"])}</strong><span class="a">by {esc(b["author"])}</span></div>'
            f'<div class="act"><a class="bk-cta" href="{esc(amazon_url(key))}" rel="sponsored nofollow noopener" target="_blank" '
            f'aria-label="{esc(b["title"])} on Amazon">Buy on Amazon</a>{watch}</div></div></li>')


def books_section(vid):
    keys = [k for k in BOOKS["videos"].get(vid, []) if k in BOOKS["books"]]
    if not keys:
        return ""
    head = "Book from this video" if len(keys) == 1 else "Books from this video"
    return SVGDEF + (f'<section class="vp-books" style="margin:30px 0">'
            f'<span class="idl">{head}</span><ul class="bk">'
            + "".join(book_row(k) for k in keys)
            + f'</ul><p style="margin:12px 0 0;font-size:13px;opacity:.65">{DISCLOSE}</p></section>')



import math, random


TREE_CSS = ""
TITLES = {}


def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
    y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
    dx = 3*u*u*(p1[0]-p0[0]) + 6*u*t*(p2[0]-p1[0]) + 3*t*t*(p3[0]-p2[0])
    dy = 3*u*u*(p1[1]-p0[1]) + 6*u*t*(p2[1]-p1[1]) + 3*t*t*(p3[1]-p2[1])
    return x, y, dx, dy


BRANCHES = [  # (p0, c1, c2, p3, leaf t values)  bottom to top, left/right interleaved
    ((498, 790), (420, 770), (330, 745), (225, 775), (.42, .72, 1.0, .2)),
    ((505, 780), (590, 760), (680, 735), (785, 765), (.42, .72, 1.0, .2)),
    ((503, 690), (420, 660), (320, 610), (195, 615), (.4, .7, 1.0, .2)),
    ((498, 680), (580, 650), (690, 600), (805, 605), (.4, .7, 1.0, .2)),
    ((502, 595), (430, 545), (340, 495), (250, 440), (.6, 1.0, .3)),
    ((500, 585), (570, 535), (660, 485), (750, 435), (.6, 1.0, .3)),
    ((500, 505), (440, 445), (390, 385), (335, 300), (.6, 1.0, .3)),
    ((500, 500), (560, 440), (620, 370), (680, 290), (.6, 1.0, .3)),
    ((500, 425), (460, 355), (430, 285), (402, 205), (.6, 1.0, .3)),
    ((500, 420), (540, 350), (570, 275), (598, 195), (.6, 1.0, .3)),
]
TRUNK = "M500 885 C488 770 522 650 502 535 C490 455 505 380 500 285"


def book_slug(key):
    t = BOOKS["books"][key]["title"].lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def tree_page_body():
    vids = {}
    for vid, keys in BOOKS["videos"].items():
        for k in keys:
            if vid in TITLES:
                vids.setdefault(k, vid)
    order = [k for k in BOOKS["books"] if k in vids]
    paths = [f'<path class="br" pathLength="1" d="{TRUNK}" style="--d:0s;stroke-width:8"/>']
    leaves, slots = [], []
    for i, (p0, c1, c2, p3, ts) in enumerate(BRANCHES):
        d = f"M{p0[0]} {p0[1]} C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {p3[0]} {p3[1]}"
        paths.append(f'<path class="br" pathLength="1" d="{d}" style="--d:{.25 + i*.12:.2f}s;stroke-width:{4 if i < 4 else 3}"/>')
        for j, t in enumerate(ts):
            x, y, dx, dy = _bez(p0, c1, c2, p3, t)
            base = math.degrees(math.atan2(dx, -dy))
            side = -1 if j % 2 == 0 else 1
            slots.append((x, y, base + side*52 + (12 if p3[0] > 500 else -12)*0))
    # trunk tip leaf
    slots.append((500, 285, 0))
    slots = slots[:len(order)]
    rnd = random.Random(7)
    data = []
    for n, (k, (x, y, a)) in enumerate(zip(order, slots)):
        b = BOOKS["books"][k]
        data.append({"s": book_slug(k), "t": b["title"], "a": b["author"], "n": b.get("note", ""), "u": amazon_url(k), "v": f"/videos/{vids[k]}/"})
        sc = 1.15 + rnd.random()*.35
        leaves.append(
            f'<g class="leaf" data-i="{n}" tabindex="0" role="button" aria-label="{esc(b["title"])} by {esc(b["author"])}" '
            f'transform="translate({x:.1f} {y:.1f}) rotate({a:.1f}) scale({sc:.2f})" style="--d:{rnd.random()*5:.1f}s">'
            f'<title>{esc(b["title"])}</title><path class="lf" d="M0 0C9-7 9-21 0-32C-9-21-9-7 0 0Z"/><path class="vein" d="M0-2V-26"/>'
            f'<circle class="ring" cy="-16" r="8"/><circle class="hit" cy="-15" r="19"/></g>')
    sparks = "".join(f'<circle class="sp" cx="{rnd.randint(60,940)}" cy="{rnd.randint(60,860)}" r="{rnd.choice([1,1.3,1.8])}" style="--d:{rnd.random()*6:.1f}s"/>' for _ in range(46))
    ground = '<path class="br" pathLength="1" d="M300 890 C400 876 450 892 500 886 C560 880 620 892 700 888" style="--d:.1s;stroke-width:2"/>'
    svg = (f'<svg class="tree" viewBox="0 0 1000 920" role="group" aria-label="A golden tree. Each leaf is a book. Select a leaf to see it.">'
           '<defs><linearGradient id="gold" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#8a6a25"/><stop offset=".5" stop-color="#c9a24a"/><stop offset="1" stop-color="#f6e3a1"/></linearGradient></defs>'
           f'{sparks}{ground}{"".join(paths)}{"".join(leaves)}'
           '<text class="cap" x="500" y="915" text-anchor="middle">YOU, TODAY</text><text class="cap top" x="500" y="150" text-anchor="middle">BETTER THAN YESTERDAY</text></svg>')
    sr = "".join(f'<li>{esc(d["t"])} by {esc(d["a"])}: <a href="{esc(d["u"])}" rel="sponsored nofollow noopener">Buy on Amazon</a>, <a href="{d["v"]}">watch why I picked it</a></li>' for d in data)
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    global TREE_CSS
    css = """<style>
.vp-wide{max-width:1180px}
.tw{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(300px,.8fr);gap:20px;align-items:center;margin-top:8px}
.tree{width:100%;height:auto;display:block;overflow:visible}
.br{fill:none;stroke:url(#gold);stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1;animation:grow 2.2s ease forwards;animation-delay:var(--d)}
@keyframes grow{to{stroke-dashoffset:0}}
.sp{fill:#f6e3a1;opacity:0;animation:tw 5s ease-in-out infinite;animation-delay:var(--d)}
@keyframes tw{0%,100%{opacity:0}50%{opacity:.7}}
.leaf{cursor:pointer;outline:none}
.lf{fill:#c9a24a;fill-opacity:.85;stroke:#f6e3a1;stroke-width:.8;transform-origin:0 0;opacity:0;animation:pop .8s ease forwards,glow 4.5s ease-in-out infinite;animation-delay:calc(1.6s + var(--d)*.2),calc(2.6s + var(--d))}
.vein{stroke:#f6e3a1;stroke-width:.7;fill:none;opacity:.6}
@keyframes pop{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}
@keyframes glow{0%,100%{filter:drop-shadow(0 0 1px rgba(246,227,161,.3))}50%{filter:drop-shadow(0 0 5px rgba(246,227,161,.75))}}
.leaf:hover .lf,.leaf:focus-visible .lf{transform:scale(1.3);fill:#f6e3a1}
.leaf.on .lf{fill:#fff3c4;fill-opacity:1;transform:scale(1.35);animation:none;opacity:1;filter:drop-shadow(0 0 9px #ffe08a) drop-shadow(0 0 20px rgba(255,204,26,.7))}
.ring{fill:none;stroke:#ffe08a;stroke-width:1.2;opacity:0}
.leaf.on .ring{animation:ring 1.4s ease-out}
@keyframes ring{from{opacity:.9;r:6}to{opacity:0;r:42}}
.hit{fill:transparent}
.cap{font-family:var(--display);font-size:15px;letter-spacing:.35em;fill:#c9a24a;opacity:0;animation:capin 1.6s ease forwards 2.4s}
.cap.top{font-size:18px;animation-delay:3.4s;fill:#f6e3a1}
@keyframes capin{to{opacity:.85}}
.leaf.seen:not(.on) .lf{fill:#f6e3a1;fill-opacity:1;animation:none;opacity:1;filter:drop-shadow(0 0 7px rgba(255,224,138,.85))}
.cnt{display:block;margin-top:18px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--g1)}
.tp{--g1:#f6e3a1;--g2:#c9a24a;position:relative;min-height:360px;padding:70px 30px 44px;border-radius:190px 190px 22px 22px;border:1px solid transparent;background:linear-gradient(#141412,#0d0d0c) padding-box,linear-gradient(180deg,#f6e3a1,#c9a24a 45%,rgba(201,162,74,.12)) border-box;text-align:center;display:flex;flex-direction:column;justify-content:center;gap:16px;box-shadow:0 0 40px rgba(201,162,74,.12)}
.tp .hint{font-family:"Great Vibes","Segoe Script",cursive;font-size:34px;line-height:1.1;color:var(--g1);margin:0}
.tp .hint small{display:block;font-family:var(--display);font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-top:12px}
.tp .note{font-family:"Great Vibes","Segoe Script",cursive;font-size:35px;line-height:1.06;color:var(--g1);margin:0 auto 4px;max-width:8.5em}
.tp .orn{display:block;height:1px;margin:2px auto;width:70%;background:linear-gradient(90deg,transparent,var(--g2),transparent);position:relative}
.tp .orn::after{content:"";position:absolute;left:50%;top:-3px;width:6px;height:6px;background:var(--g2);transform:translateX(-50%) rotate(45deg)}
.tp strong{display:block;font-size:21px;line-height:1.2}.tp .au{opacity:.6;font-size:14px;letter-spacing:.03em}
.tp .act{display:flex;gap:16px;justify-content:center;align-items:center;flex-wrap:wrap;margin-top:6px}
.tp .b{display:inline-flex;text-decoration:none;font-weight:600;font-size:13.5px;letter-spacing:.09em;text-transform:uppercase;padding:11px 22px;border-radius:999px;color:var(--g1);border:1px solid var(--g2);transition:background-color .2s,color .2s,box-shadow .2s}
.tp .b:hover,.tp .b:focus-visible{background:linear-gradient(115deg,var(--g2),var(--g1));color:#121211;box-shadow:0 0 22px rgba(201,162,74,.35)}
.tp .v{color:var(--paper);opacity:.85;text-decoration:none;font-size:14px;border-bottom:1px solid rgba(201,162,74,.5);padding:11px 4px}
.tp .v:hover{opacity:1;color:var(--g1)}
.tp .cnt{margin-top:10px}
.tp.one{max-width:460px;margin:26px auto 0}.vp-narrow{max-width:720px}.tp .vl{flex-direction:column;gap:2px}.tp .vl .v{padding:6px 4px}\n.tp .sw{animation:swap .55s ease both}
@keyframes swap{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media(max-width:820px){.tw{grid-template-columns:1fr}.tp{min-height:0;padding:64px 22px 34px}}
@media(prefers-reduced-motion:reduce){.br{animation:none;stroke-dashoffset:0}.lf{animation:none;opacity:1}.sp{animation:none;opacity:.4}.leaf.on .ring{animation:none}}
</style>
<noscript><style>.sr{position:static;width:auto;height:auto;clip:auto;white-space:normal}.br{stroke-dashoffset:0;animation:none}.lf{opacity:1;animation:none}</style></noscript>"""
    TREE_CSS = css
    script = """<script>(function(){var D=%s;var tp=document.getElementById('tp');var cur=-1;
function show(i,pulse){if(i===cur&&!pulse)return;cur=i;var d=D[i];
document.querySelectorAll('.leaf.on').forEach(function(e){e.classList.remove('on')});
var lf=document.querySelector('.leaf[data-i="'+i+'"]');if(lf){void lf.getBoundingClientRect();lf.classList.add('on','seen')}
var n=document.querySelectorAll('.leaf.seen').length;
tp.innerHTML='';var w=document.createElement('div');w.className='sw';
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=x;return e}
w.appendChild(el('p','note',d.n));w.appendChild(el('i','orn'));
var t=el('div');t.appendChild(el('strong','',d.t));t.appendChild(el('span','au','by '+d.a));w.appendChild(t);
var a=el('div','act');var b=el('a','b','Buy on Amazon');b.href=d.u;b.rel='sponsored nofollow noopener';b.target='_blank';a.appendChild(b);
var v=el('a','v','\\u25B6  Hear why I picked it');v.href=d.v;a.appendChild(v);w.appendChild(a);w.appendChild(el('span','cnt',n+' of '+D.length+' leaves lit'));tp.appendChild(w);if(pulse&&history.replaceState)history.replaceState(null,'','#'+d.s)}
document.querySelectorAll('.leaf').forEach(function(l){var i=+l.getAttribute('data-i');
l.addEventListener('click',function(){show(i,true)});l.addEventListener('mouseenter',function(){show(i)});l.addEventListener('focus',function(){show(i)});
l.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();show(i,true)}})});
var h=decodeURIComponent((location.hash||'').slice(1));if(h){for(var j=0;j<D.length;j++){if(D[j].s===h){setTimeout(function(k){return function(){show(k,true)}}(j),2400);break}}}
})();</script>""" % js
    return (css + '<div class="tw"><div>' + svg + '</div><div class="tp" id="tp" aria-live="polite"><p class="hint">Touch a leaf.<small>Every leaf is a book that helped me grow</small></p></div></div>'
            f'<ul class="sr">{sr}</ul>' + script)


def books_page():
    url = f"{SITE}/books/"
    desc = "Books for growing a little every day, all recommended in Cris Calin's videos, each with a note on the habit it helps you build."
    byb = {}
    for vid, keys in BOOKS["videos"].items():
        for k in keys:
            byb.setdefault(k, []).append(vid)
    body = [HEAD.format(title="Better than yesterday, one page at a time | Cris Calin", desc=esc(desc), url=url, ogtype="website",
                        ogtitle="Better than yesterday, one page at a time", image=f"{SITE}/img/og-2026.jpg",
                        ld=json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Better than yesterday, one page at a time", "url": url}),
                        cf=CF, fw="100%", ar="16/9"),
            "<h1>Better than yesterday, one page at a time.</h1>", SVGDEF,
            f'<p class="vp-meta">The books behind my <a href="/videos/">videos</a>, each with the habit it helps you build. {DISCLOSE}</p>', ]
    body.append(tree_page_body())
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body).replace('<main class="vp">', '<main class="vp vp-wide">', 1)


def book_page(key, vids_of):
    b = BOOKS["books"][key]
    slug = book_slug(key)
    url = f"{SITE}/books/{slug}/"
    note = b.get("note", "")
    title = f"{b['title']} by {b['author']} | Cris Calin"
    desc = f"{b['title']} by {b['author']}: {note} A book from Cris Calin's videos."
    tree_page_body()
    vids_of = [x for x in vids_of if x in TITLES]
    watch = "".join(f'<a class="v" href="/videos/{vid}/">&#9654;&nbsp; {esc(TITLES.get(vid, "Watch the video"))}</a>' for vid in vids_of)
    card = (f'<div class="tp one"><div><p class="note">{esc(note)}</p><i class="orn"></i>'
            f'<strong>{esc(b["title"])}</strong><span class="au">by {esc(b["author"])}</span>'
            f'<div class="act"><a class="b" href="{esc(amazon_url(key))}" rel="sponsored nofollow noopener" target="_blank">Buy on Amazon</a></div>'
            f'<div class="act vl">{watch}</div></div></div>')
    body = [HEAD.format(title=esc(title), desc=esc(desc), url=url, ogtype="website", ogtitle=esc(b["title"]),
                        image=f"{SITE}/img/og-2026.jpg",
                        ld=json.dumps({"@context": "https://schema.org", "@type": "Book", "name": b["title"], "author": {"@type": "Person", "name": b["author"]}, "url": url}, ensure_ascii=False),
                        cf=CF, fw="100%", ar="16/9"),
            TREE_CSS, f'<h1 style="font-size:clamp(28px,4.5vw,44px)">{esc(b["title"])}</h1>',
            f'<p class="vp-meta">by {esc(b["author"])} &middot; from my videos. {DISCLOSE}</p>', card,
            f'<p style="text-align:center;margin-top:30px"><a href="/books/#{slug}">&larr; Back to the tree of books</a></p>',
            FOOT.format(year=date.today().year)]
    return "\n".join(body).replace('<main class="vp">', '<main class="vp vp-narrow">', 1)


def yt_thumb(vid, short):
    """Highest-resolution YouTube poster: oar2 is a true 1080x1920 frame for Shorts, maxresdefault 1280x720 for long videos."""
    return f"https://i.ytimg.com/vi/{vid}/{'oar2' if short else 'maxresdefault'}.jpg"


def thumb_img(vid, short, w, h):
    if not short and (ROOT / "img" / "longs" / f"{vid}-full.webp").exists():
        fb = f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"
        return (f'<img src="/img/longs/{vid}-1280.webp" srcset="/img/longs/{vid}-1280.webp 1280w, /img/longs/{vid}-full.webp 1920w" '
                f'sizes="(max-width:900px) 100vw, 50vw" alt="" loading="lazy" width="1280" height="720" '
                f'onerror="this.onerror=null;this.removeAttribute(\'srcset\');this.src=\'{fb}\'">')
    if short and (ROOT / "img" / "shorts" / "hi" / f"{vid}.webp").exists():
        # her own cover file at full 1080x1920; YouTube oar2 / hqdefault only as fallbacks
        return (f'<img src="/img/shorts/hi/{vid}.webp" alt="" loading="lazy" width="1080" height="1920" '
                f'onerror="this.onerror=function(){{this.onerror=null;this.src=\'https://i.ytimg.com/vi/{vid}/hqdefault.jpg\'}};this.src=\'https://i.ytimg.com/vi/{vid}/oar2.jpg\'">')
    fb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    return (f'<img src="{yt_thumb(vid, short)}" alt="" loading="lazy" width="{w}" height="{h}" '
            f'onerror="this.onerror=null;this.src=\'{fb}\'">')


def card(v):
    return (f'<li><a href="/videos/{v["id"]}/">' + thumb_img(v["id"], True, 720, 1280) + f'<span>{esc(v["title"])}</span></a></li>')


def video_page(v, is_short, others):
    vid, title = v["id"], v["title"] or "Video by Cris Calin"
    url = f"{SITE}/videos/{vid}/"
    desc = short_desc(v.get("description")) if (v.get("description") or "").strip() else (main_idea(v) or FALLBACK)
    thumb = yt_thumb(vid, is_short)
    watch = f"https://www.youtube.com/shorts/{vid}" if is_short else f"https://www.youtube.com/watch?v={vid}"
    ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": title,
          "description": desc, "thumbnailUrl": [thumb],
          "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}", "contentUrl": watch, "url": url,
          "inLanguage": "en",
          "author": {"@type": "Person", "name": "Cris Calin", "url": SITE + "/"}}
    if v.get("published"):
        ld["uploadDate"] = v["published"] + "T00:00:00Z"
    head = HEAD.format(title=esc(f"{title} | Cris Calin"), desc=esc(desc), url=url, ogtype="video.other",
                       ogtitle=esc(title), image=thumb, ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
                       cf=CF, fw="420px" if is_short else "100%", ar="9/16" if is_short else "16/9")
    idea = main_idea(v)
    has_desc = bool((v.get("description") or "").strip())
    frame = (f'<div class="vp-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0&amp;playsinline=1" '
             f'title="{esc(title)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
    idea_html = (f'<div class="idea"><span class="idl">The idea</span><p>{esc(idea)}</p></div>' if idea else "")
    text_html = (f'<div class="vp-text">{paragraphs(v.get("description"))}</div>' if has_desc else "")
    cta = ('<div class="vp-cta"><a class="gbtn" href="https://www.youtube.com/@criscalin?sub_confirmation=1">Subscribe on YouTube</a></div>')
    side = idea_html + books_section(vid) + text_html + cta + NEWS
    head_html = (f"<h1>{esc(title)}</h1>",
                 f'<p class="vp-meta">{"Short" if is_short else "Full video"} by Cris Calin'
                 + (f' &middot; <time datetime="{v["published"]}">{v["published"]}</time>' if v.get("published") else "") + "</p>")
    if is_short:
        body = [head, *head_html, f'<div class="vp-split"><div>{frame}</div><div class="vp-side">{side}</div></div>']
    else:
        body = [head, *head_html, frame, side]
    if others:
        body += ["<h2>More from Cris</h2>", '<ul class="vp-list">', *map(card, others), "</ul>"]
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body)


VX_CSS = """<style>
.vp-wide{max-width:1180px}
.vx-hero{text-align:center;padding:18px 0 8px}
.vx-kick{display:block;font-size:12px;font-weight:600;letter-spacing:.28em;text-transform:uppercase;color:#c9a24a;margin-bottom:14px}
.vx-hero h1{font-size:clamp(34px,5.6vw,66px);line-height:1.02;margin:0 auto;max-width:15em}
.vx-hero p{font-family:var(--serif,Georgia,serif);font-size:clamp(18px,2vw,22px);color:#dcd8cf;margin:16px auto 0;max-width:30em}
.vx-orn{display:block;height:1px;margin:26px auto 12px;width:min(320px,60%);background:linear-gradient(90deg,transparent,#c9a24a,transparent);position:relative}
.vx-orn::after{content:"";position:absolute;left:50%;top:-3px;width:7px;height:7px;background:#c9a24a;transform:translateX(-50%) rotate(45deg)}
.vx-count{display:block;font-size:12.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted)}
.vx-h{display:flex;align-items:center;gap:16px;margin:54px 0 22px;font-size:13px;font-weight:600;letter-spacing:.26em;text-transform:uppercase;color:#f6e3a1}
.vx-h::before,.vx-h::after{content:"";height:1px;flex:1;background:linear-gradient(90deg,transparent,rgba(201,162,74,.55))}
.vx-h::after{background:linear-gradient(270deg,transparent,rgba(201,162,74,.55))}
.vx-card{position:relative;display:flex;flex-direction:column;text-decoration:none;color:var(--paper);border-radius:16px;overflow:hidden;border:1px solid transparent;background:linear-gradient(#141412,#0d0d0c) padding-box,linear-gradient(170deg,#f6e3a1,#c9a24a 40%,rgba(201,162,74,.16)) border-box;transition:transform .25s ease,box-shadow .25s ease}
.vx-card:hover,.vx-card:focus-within{transform:translateY(-4px);box-shadow:0 16px 36px rgba(0,0,0,.55),0 0 28px rgba(201,162,74,.14)}
.vx-th{position:relative;display:block;background:#0b0b0a}
.vx-th img{display:block;width:100%;object-fit:cover}
.vx-th::after{content:"";position:absolute;left:50%;top:50%;width:48px;height:48px;margin:-24px 0 0 -24px;border-radius:50%;background:rgba(14,14,14,.72) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M8 5v14l11-7z' fill='%23f6e3a1'/%3E%3C/svg%3E") 55% 50%/20px no-repeat;border:1px solid #c9a24a;transition:transform .2s ease,background-color .2s}
.vx-card:hover .vx-th::after{transform:scale(1.12);background-color:rgba(201,162,74,.9)}
.vx-body{display:flex;flex-direction:column;gap:8px;padding:14px 16px 16px;flex:1}
.vx-t{font-weight:700;line-height:1.28;font-size:15.5px}
.vx-book{margin-top:auto;font-size:12.5px;color:#c9a24a;text-decoration:none;letter-spacing:.03em}
.vx-book:hover{color:#f6e3a1;text-decoration:underline}
.vx-feat{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:0}
.vx-feat .vx-th img{aspect-ratio:16/9}
.vx-feat .vx-body{padding:26px 28px;justify-content:center}
.vx-feat .vx-t{font-size:clamp(21px,2.4vw,30px);line-height:1.15}
.vx-new{font-size:11.5px;font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:#c9a24a}
.vx-longs{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.vx-longs .vx-th img{aspect-ratio:16/9}
.vx-shorts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.vx-shorts .vx-th img{aspect-ratio:9/16}
.vx-shorts .vx-t{font-size:14.5px}
.vx-tree{display:block;margin:56px 0 0;text-align:center;text-decoration:none;color:#dcd8cf;font-family:var(--serif,Georgia,serif);font-size:19px}
.vx-tree b{display:block;font-family:"Great Vibes","Segoe Script",cursive;font-weight:400;font-size:38px;color:#f6e3a1;margin-bottom:6px}
.vx-tree span{border-bottom:1px solid rgba(201,162,74,.6)}
.vx-tree:hover span{color:#f6e3a1}
@media(max-width:900px){.vx-shorts{grid-template-columns:repeat(3,minmax(0,1fr))}.vx-feat{grid-template-columns:1fr}}
@media(max-width:620px){.vx-shorts{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.vx-longs{grid-template-columns:1fr}.vx-body{padding:12px 12px 14px}}
@media(prefers-reduced-motion:reduce){.vx-card{transition:none}.vx-card:hover{transform:none}}
</style>"""


def vx_card(v, featured=False, short=False):
    keys = [k for k in BOOKS["videos"].get(v["id"], []) if k in BOOKS["books"]]
    book = ""
    if keys:
        k = keys[0]
        book = f'<a class="vx-book" href="/books/{book_slug(k)}/">&#128214; {esc(BOOKS["books"][k]["title"])}</a>'
    new = '<span class="vx-new">Newest talk</span>' if featured else ""
    return (f'<li><div class="vx-card{" vx-feat" if featured else ""}"><a class="vx-th" href="/videos/{v["id"]}/" aria-label="{esc(v["title"])}">'
            + thumb_img(v["id"], short, 720 if short else 1280, 1280 if short else 720) + '</a>'
            f'<div class="vx-body">{new}<a class="vx-t" href="/videos/{v["id"]}/" style="color:inherit;text-decoration:none">{esc(v["title"])}</a>{book}</div></div></li>')


def index_page(shorts, longs):
    url = f"{SITE}/videos/"
    desc = ("All videos by Cris Calin: full-length talks and short, practical ideas about leaders, "
            "teams, conflict and the people behind the job titles.")
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Videos by Cris Calin",
          "url": url, "description": desc}
    body = [HEAD.format(title="All videos | Cris Calin", desc=esc(desc), url=url, ogtype="website",
                        ogtitle="All videos by Cris Calin", image=f"{SITE}/img/og-2026.jpg",
                        ld=json.dumps(ld), cf=CF, fw="100%", ar="16/9"),
            VX_CSS,
            '<div class="vx-hero"><span class="vx-kick">The videos</span>'
            '<h1>Better than yesterday, one idea at a time.</h1>'
            '<p>Small, honest steps for the hard moments at work. Watch one tonight, use it tomorrow.</p>'
            '<i class="vx-orn"></i>'
            f'<span class="vx-count">{len(longs)} full talks &middot; {len(shorts)} shorts</span></div>']
    if longs:
        body += ['<h2 class="vx-h">Full talks</h2>', f'<ul style="list-style:none;padding:0;margin:0">{vx_card(longs[0], True)}</ul>']
        if len(longs) > 1:
            body += ['<ul class="vx-longs">', *[vx_card(v) for v in longs[1:]], "</ul>"]
    if shorts:
        body += ['<h2 class="vx-h">One minute, one idea</h2>', '<ul class="vx-shorts">', *[vx_card(v, short=True) for v in shorts], "</ul>"]
    body += ['<a class="vx-tree" href="/books/"><b>Every idea grows from a book.</b><span>Walk the tree of books</span></a>', NEWS]
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body).replace('<main class="vp">', '<main class="vp vp-wide">', 1)


def sitemap(entries):
    rows = "\n".join(f"  <url><loc>{esc(u)}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>"
                     for u, d in entries)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "\n</urlset>\n")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def main():
    data = json.loads((ROOT / "videos.json").read_text(encoding="utf-8"))
    shorts = [v for v in data.get("shorts", []) if ID_RE.match(v.get("id", ""))]
    longs = [v for v in data.get("long", []) if ID_RE.match(v.get("id", ""))]
    allv = [(v, False) for v in longs] + [(v, True) for v in shorts]
    for v, is_short in allv:
        others = ([o for o in longs if o["id"] != v["id"]][:2] + [o for o in shorts if o["id"] != v["id"]])[:6]
        write(ROOT / "videos" / v["id"] / "index.html", video_page(v, is_short, others))
    write(ROOT / "videos" / "index.html", index_page(shorts, longs))
    for v, _ in allv:
        TITLES[v["id"]] = v["title"]
    write(ROOT / "books" / "index.html", books_page())
    by = {}
    for vid, keys in BOOKS["videos"].items():
        for k in keys:
            by.setdefault(k, []).append(vid)
    for k, vl in by.items():
        if k in BOOKS["books"] and any(x in TITLES for x in vl):
            write(ROOT / "books" / book_slug(k) / "index.html", book_page(k, vl))
    newest = max((v.get("published", "") for v, _ in allv), default="") or None
    entries = [(SITE + "/", newest), (SITE + "/videos/", newest), (SITE + "/books/", newest)]
    entries += [(f"{SITE}/books/{book_slug(k)}/", newest) for k in BOOKS["books"] if any(k in l and vv in TITLES for vv, l in BOOKS["videos"].items())]
    entries += [(f"{SITE}/videos/{v['id']}/", v.get("published") or None) for v, _ in allv]
    write(ROOT / "sitemap.xml", sitemap(entries))
    print(f"built {len(allv)} video pages")


if __name__ == "__main__":
    main()
