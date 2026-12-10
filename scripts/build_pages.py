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
<main class="vp">
<nav class="vp-nav" aria-label="Site"><a href="/">criscalin.com</a><a href="/videos/">All videos</a><a href="/books/">Books</a><a href="https://www.youtube.com/@criscalin?sub_confirmation=1">Subscribe on YouTube</a></nav>
"""
FOOT = """</main>
<footer class="foot">
  <img class="foot-sig" src="/img/signature-white.png" alt="Cris Calin" width="300" height="79" loading="lazy">
  <p class="small">&copy; {year} Cris Calin. No cookies, no ad trackers. Only anonymous visit counts.</p>
</footer>
</body>
</html>
"""


NEWS = ('<aside class="vp-news" style="margin:40px 0;padding:24px 26px;border-radius:14px;background:#f5c400;color:#111">'
        '<h2 style="margin:0 0 8px;font-size:26px">One small step a week, in your inbox.</h2>'
        '<p style="margin:0 0 16px">Get the free guide <em>Calm before you answer: 7 small steps for the hard moments at work</em>. One short email a week. Unsubscribe anytime.</p>'
        '<a class="btn btn-k" href="https://criscalin.beehiiv.com/subscribe" rel="noopener">Get the free guide</a></aside>')


def esc(s):
    return html.escape(s or "", quote=True)


def short_desc(text, n=155):
    t = re.sub(r"\s+", " ", URL_RE.sub("", text or "")).strip()
    t = re.sub(r"#\w+", "", t).strip() or FALLBACK
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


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
    return SVGDEF + (f'<section class="vp-books" style="margin:34px 0;padding:22px 24px;border-radius:14px;background:#faf6e8;color:#111">'
            f'<h2 style="margin:0 0 14px;font-size:26px">{head}</h2><ul class="bk">'
            + "".join(book_row(k) for k in keys)
            + f'</ul><p style="margin:6px 0 0;font-size:14px;opacity:.75">{DISCLOSE}</p></section>')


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
            f'<p class="vp-meta">The books behind my <a href="/videos/">videos</a>, each with the habit it helps you build. {DISCLOSE}</p>', '<ul class="bk">']
    for k in BOOKS["books"]:
        if k in byb:
            body.append(book_row(k, byb[k][0]))
    body.append("</ul>")
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body).replace('<main class="vp">', '<main class="vp vp-wide">', 1)


def card(v):
    return (f'<li><a href="/videos/{v["id"]}/"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" '
            f'alt="" loading="lazy" width="480" height="360"><span>{esc(v["title"])}</span></a></li>')


def video_page(v, is_short, others):
    vid, title = v["id"], v["title"] or "Video by Cris Calin"
    url = f"{SITE}/videos/{vid}/"
    desc = short_desc(v.get("description"))
    thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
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
    body = [head,
            f"<h1>{esc(title)}</h1>",
            f'<p class="vp-meta">{"Short" if is_short else "Full video"} by Cris Calin'
            + (f' &middot; <time datetime="{v["published"]}">{v["published"]}</time>' if v.get("published") else "") + "</p>",
            f'<div class="vp-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0&amp;playsinline=1" '
            f'title="{esc(title)}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>',
            f'<div class="vp-text">{paragraphs(v.get("description"))}</div>',
            books_section(vid),
            '<div class="vp-cta"><a class="btn btn-y" href="https://www.youtube.com/@criscalin?sub_confirmation=1">Subscribe on YouTube</a>'
            f'<a class="btn btn-ghost" href="{watch}">Watch on YouTube</a></div>',
            NEWS]
    if others:
        body += ["<h2>More from Cris</h2>", '<ul class="vp-list">', *map(card, others), "</ul>"]
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body)


def index_page(shorts, longs):
    url = f"{SITE}/videos/"
    desc = ("All videos by Cris Calin: full-length talks and short, practical ideas about leaders, "
            "teams, conflict and the people behind the job titles.")
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Videos by Cris Calin",
          "url": url, "description": desc}
    body = [HEAD.format(title="All videos | Cris Calin", desc=esc(desc), url=url, ogtype="website",
                        ogtitle="All videos by Cris Calin", image=f"{SITE}/img/og-2026.jpg",
                        ld=json.dumps(ld), cf=CF, fw="100%", ar="16/9"),
            "<h1>All videos</h1>",
            '<p class="vp-meta">Small steps you can use at work tomorrow. Better than yesterday.</p>', NEWS]
    if longs:
        body += ["<h2>Full videos</h2>", '<ul class="vp-list">', *map(card, longs), "</ul>"]
    if shorts:
        body += ["<h2>Shorts</h2>", '<ul class="vp-list">', *map(card, shorts), "</ul>"]
    body.append(FOOT.format(year=date.today().year))
    return "\n".join(body)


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
    write(ROOT / "books" / "index.html", books_page())
    newest = max((v.get("published", "") for v, _ in allv), default="") or None
    entries = [(SITE + "/", newest), (SITE + "/videos/", newest), (SITE + "/books/", newest)]
    entries += [(f"{SITE}/videos/{v['id']}/", v.get("published") or None) for v, _ in allv]
    write(ROOT / "sitemap.xml", sitemap(entries))
    print(f"built {len(allv)} video pages")


if __name__ == "__main__":
    main()
