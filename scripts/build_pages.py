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
.bk{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:22px}}
.bk li{{--bg:#ffcc1a;--ink:#0e0e0e;--acc:#0e0e0e;--c:rgba(14,14,14,.09);--btn:#0e0e0e;--btnt:#ffcc1a;position:relative;overflow:hidden;isolation:isolate;display:flex;flex-direction:column;justify-content:space-between;gap:26px;min-height:300px;padding:26px 26px 22px;border-radius:30px 30px 30px 110px;background:var(--bg);color:var(--ink);transition:transform .25s ease,box-shadow .25s ease}}
.bk li::before{{content:"";position:absolute;z-index:-1;width:230px;height:230px;border-radius:50%;background:var(--c);top:-70px;right:-60px;transition:transform .45s ease}}
.bk li::after{{content:"";position:absolute;z-index:-1;width:110px;height:110px;border-radius:50%;border:14px solid var(--c);bottom:70px;right:34px;transition:transform .45s ease}}
.bk li:hover{{transform:translateY(-5px) rotate(-.4deg);box-shadow:0 18px 40px rgba(0,0,0,.45)}}
.bk li:hover::before{{transform:scale(1.18)}}.bk li:hover::after{{transform:scale(1.35) translate(-8px,-8px)}}
.bk li:nth-child(5n+2){{--bg:#f4f1ea;--c:rgba(255,204,26,.6);border-radius:30px 110px 30px 30px}}
.bk li:nth-child(5n+3){{--bg:#9fd3b4;--ink:#071f26;--c:rgba(7,31,38,.1);--btn:#071f26;--btnt:#9fd3b4;border-radius:110px 30px 30px 30px}}
.bk li:nth-child(5n+4){{--bg:#181816;--ink:#f4f1ea;--acc:#ffcc1a;--c:rgba(255,204,26,.13);--btn:#ffcc1a;--btnt:#0e0e0e;border-radius:30px 30px 110px 30px;outline:1px solid #2c2b28;outline-offset:-1px}}
.bk li:nth-child(5n+5){{--bg:#0b3a44;--ink:#f4f1ea;--acc:#9fd3b4;--c:rgba(159,211,180,.15);--btn:#9fd3b4;--btnt:#071f26}}
.bk .note{{font-family:"Great Vibes","Segoe Script",cursive;font-size:38px;line-height:1.02;color:var(--acc);max-width:11em}}
.bk .t strong{{display:block;font-weight:800;font-size:21px;line-height:1.15}}
.bk .a{{display:block;opacity:.7;font-size:14.5px;margin-top:3px}}
.bk .act{{display:flex;align-items:center;gap:10px}}
.bk-cta{{display:inline-flex;align-items:center;justify-content:center;text-decoration:none;font-weight:700;font-size:15px;letter-spacing:.01em;padding:13px 20px;white-space:nowrap;border-radius:999px;background:var(--btn);color:var(--btnt);transition:transform .15s ease,box-shadow .15s ease}}
.bk-cta:hover,.bk-cta:focus-visible{{transform:scale(1.06);box-shadow:0 6px 18px rgba(0,0,0,.3)}}
.bk-cta.vid{{width:48px;height:48px;padding:0;background:transparent;color:var(--ink);border:2px solid var(--ink);font-size:15px;position:relative}}
.bk-cta.vid span{{display:none;position:absolute;left:58px;white-space:nowrap;font-weight:600;font-size:14px;opacity:0;transform:translateX(-6px);transition:all .2s ease;pointer-events:none}}
.bk-cta.vid:hover,.bk-cta.vid:focus-visible{{background:var(--ink);color:var(--bg);transform:scale(1.12)}}
.bk-cta.vid:hover span,.bk-cta.vid:focus-visible span{{opacity:1;transform:none;color:var(--ink)}}
.bk .vidlbl{{font-size:14px;font-weight:600;opacity:.85;white-space:nowrap}}
@media(max-width:520px){{.bk{{grid-template-columns:1fr}}.bk-cta.vid span{{display:none}}}}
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


def book_row(key, vid=None):
    b = BOOKS["books"][key]
    note = b.get("note") or "Get the book"
    watch = (f'<a class="bk-cta vid" href="/videos/{vid}/" aria-label="Watch the video where I explain why I picked {esc(b["title"])}">&#9654;</a>'
             f'<span class="vidlbl">Hear why</span>' if vid else "")
    return (f'<li><p class="note">{esc(note)}</p><div><div class="t"><strong>{esc(b["title"])}</strong><span class="a">by {esc(b["author"])}</span></div>'
            f'<div class="act" style="margin-top:16px"><a class="bk-cta" href="{esc(amazon_url(key))}" rel="sponsored nofollow noopener" target="_blank" '
            f'aria-label="{esc(b["title"])} on Amazon">Buy on Amazon &rarr;</a>{watch}</div></div></li>')


def books_section(vid):
    keys = [k for k in BOOKS["videos"].get(vid, []) if k in BOOKS["books"]]
    if not keys:
        return ""
    head = "Book from this video" if len(keys) == 1 else "Books from this video"
    return (f'<section class="vp-books" style="margin:34px 0;padding:22px 24px;border-radius:14px;background:#faf6e8;color:#111">'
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
            "<h1>Better than yesterday, one page at a time.</h1>",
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
