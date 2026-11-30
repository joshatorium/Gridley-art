#!/usr/bin/env python3
"""Generate one static page per work from artworks.json, plus sitemap.xml.

Usage (from the site folder):
    python3 tools/generate.py

Edit artworks.json first, then run this. It rewrites
artwork-<id>.html for every work and sitemap.xml.
It never edits index.html, about.html, contact.html or styles.css.
No dependencies — Python 3 standard library only.
"""
import html
import json
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, urlparse

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://gridley.art"

STATUS_LABELS = {
    "available": "Available",
    "sold": "Sold",
    "reserved": "Reserved",
    "price_to_decide": "Price to decide",
}


def money(n):
    return f"${n:,}"


def status_html(w):
    # Sold works show only the Sold badge — never a sold price.
    if w["status"] == "sold":
        return '<p class="status-line"><span class="badge badge-sold">Sold</span></p>'
    if w["status"] == "price_to_decide":
        return '<p class="status-line"><span class="badge">Price to decide</span> &nbsp;Enquire for the price.</p>'
    label = STATUS_LABELS.get(w["status"], w["status"])
    price = f" &nbsp;<strong>{money(w['price'])}</strong>" if w.get("price") else ""
    return f'<p class="status-line"><span class="badge">{label}</span>{price}</p>'


def frame(w):
    """landscape or portrait. Inch size when known, else the photo pixels."""
    width = w.get("width") or w.get("photo_width")
    height = w.get("height") or w.get("photo_height")
    if width and height:
        return "landscape" if width >= height else "portrait"
    return "landscape"


def dims_text(w):
    """Sizes are listed height by width, e.g. '36 × 24 in' for a 36 in tall,
    24 in wide work. The stored width/height are the true horizontal and
    vertical inches; the display order is height first, per Joshua."""
    if w.get("width") and w.get("height"):
        return f"{w['height']} × {w['width']} in"
    return "Size to be added"


def json_ld(w):
    data = {
        "@context": "https://schema.org",
        "@type": "VisualArtwork",
        "name": w["title"],
        "creator": {"@type": "Person", "name": "Joshua Patrick Gridley"},
        "artMedium": w["medium"],
        "description": w["description"],
        "url": f"{BASE}/artwork-{w['id']}.html",
    }
    if w.get("width") and w.get("height"):
        data["width"] = {"@type": "QuantitativeValue", "value": w["width"], "unitCode": "INH"}
        data["height"] = {"@type": "QuantitativeValue", "value": w["height"], "unitCode": "INH"}
    # Sold works never carry an offer/price in the structured data either.
    if w.get("price") and w["status"] != "sold":
        data["offers"] = {
            "@type": "Offer",
            "price": w["price"],
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
        }
    return json.dumps(data, indent=2)


def art_visual(w):
    """Real <img> when the photo file exists, placeholder block otherwise."""
    dims = dims_text(w)
    alt = f"{html.escape(w['title'])} — original {html.escape(w['medium'].lower())}"
    if w.get("width") and w.get("height"):
        alt += f", {dims}"
    if (ROOT / w["image"]).exists():
        # Width/height reserve the photo's space before it loads, so the
        # page does not jump (layout shift). Photo pixels are in artworks.json.
        size = (f' width="{w["photo_width"]}" height="{w["photo_height"]}"'
                if w.get("photo_width") and w.get("photo_height") else "")
        return (f'<img src="{html.escape(w["image"])}"{size} '
                f'alt="{alt}" '
                f'class="art-photo {frame(w)}">')
    return (f'<div class="art-frame {frame(w)}" role="img" aria-label="Photo coming soon: {html.escape(w["title"])}">'
            f'<div class="art-frame-inner">'
            f'<p class="art-frame-title">{html.escape(w["title"])}</p>'
            f'<p class="art-frame-note">PHOTO COMING SOON · {dims.upper()}</p>'
            f'</div></div>')


def og_image(w):
    if (ROOT / w["image"]).exists():
        return f'  <meta property="og:image" content="{BASE}/{html.escape(w["image"])}">\n'
    return '  <!-- TODO: add og:image once the real photo is in /images. Do not point it at a missing file. -->\n'


def youtube_id(url):
    """YouTube video ID from a watch, Shorts, or youtu.be link; else None."""
    if not url:
        return None
    u = urlparse(url)
    host = (u.hostname or "").lower()
    if host.endswith("youtube.com"):
        if u.path.startswith("/shorts/"):
            parts = u.path.split("/")
            return parts[2] if len(parts) > 2 and parts[2] else None
        if u.path == "/watch":
            return parse_qs(u.query).get("v", [None])[0]
    if host == "youtu.be":
        return u.path.lstrip("/") or None
    return None


def instagram_shortcode(url):
    """Instagram reel shortcode from a /reel/<code>/ link; else None."""
    if not url:
        return None
    u = urlparse(url)
    host = (u.hostname or "").lower()
    if host.endswith("instagram.com"):
        parts = [p for p in u.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("reel", "reels", "p"):
            return parts[1]
    return None


def _video_entries(w):
    """The work's videos as a list of dicts, in display order. A 'videos'
    list wins; a single 'video_url' becomes a one-item list."""
    videos = w.get("videos")
    if isinstance(videos, list) and videos:
        return videos
    if w.get("video_url"):
        return [{"url": w["video_url"]}]
    return []


def _video_facade(w, v):
    """Click-to-play facade for one video. YouTube keeps its i.ytimg.com
    thumbnail; Instagram uses the local thumb from the entry (its CDN links
    expire, so we host a copy). Returns (anchor_html, provider)."""
    url = v["url"]
    title = html.escape(w["title"])
    label = v.get("label")
    yt = youtube_id(url)
    ig = instagram_shortcode(url)
    if yt:
        vertical = "/shorts/" in url
        thumb = f"https://i.ytimg.com/vi/{yt}/hqdefault.jpg"
        attrs = f'data-youtube="{yt}" data-youtube-title="Watch {title} come to life"'
        provider = "YouTube"
    elif ig:
        vertical = True  # reels are vertical
        thumb = v.get("thumb") or ""
        attrs = f'data-instagram="{ig}" data-instagram-title="Watch {title} come to life"'
        provider = "Instagram"
    else:
        return "", None
    cls = "video-facade vertical" if vertical else "video-facade"
    aria = f"Play the video: {title} in progress"
    if label:
        aria += f" — {html.escape(label)}"
    anchor = (
        f'<a class="{cls}" href="{html.escape(url)}" target="_blank" rel="noopener" '
        f'{attrs} aria-label="{aria}">'
        f'<img src="{html.escape(thumb)}" alt="" loading="lazy">'
        f'<span class="video-play" aria-hidden="true">'
        f'<svg viewBox="0 0 24 24" width="64" height="64"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'
        f'</span></a>')
    return anchor, provider


def story_section(w):
    """The story behind a painting, in Joshua's own words. Empty when the
    work has no story. A commission story adds a line that the work was a
    commission and that Joshua takes commissions, with a link to contact.
    A commission work with no story text shows only that line, with no
    "The story" heading."""
    story = w.get("story")
    if not story:
        return ""
    if story.get("commission") and not story.get("text"):
        return ('<section class="artwork-media" aria-label="About this painting">'
                "<p>This painting was made as a commission. "
                "Joshua also takes commissions — "
                '<a href="contact.html">get in touch</a> to talk about one.</p>'
                "</section>")
    if not story.get("text"):
        return ""
    parts = ['<section class="artwork-media" aria-label="The story of this painting">',
             "<h2>The story</h2>",
             f"<p>{html.escape(story['text'])}</p>"]
    if story.get("commission"):
        parts.append(
            '<p>This painting was made as a commission. '
            'Joshua also takes commissions — '
            '<a href="contact.html">get in touch</a> to talk about one.</p>')
    parts.append("</section>")
    return "\n".join(parts)


def media_section(w):
    """Extra media under the painting: framed photo and/or progress videos.
    Empty when the work has neither. Each video is a click-to-play facade:
    a thumbnail that loads the player only when tapped, so the page stays
    fast. Without JavaScript each facade is a plain link to the video."""
    parts = []
    framed = w.get("framed_image")
    if framed and (ROOT / framed).exists():
        caption = html.escape(w.get("framed_caption") or "Framed")
        parts.append(
            f'<figure class="framed-photo">'
            f'<img src="{html.escape(framed)}" alt="{html.escape(w.get("framed_alt") or (w["title"] + " — framed"))}" loading="lazy">'
            f'<figcaption>{caption}</figcaption></figure>')
    facades = []
    providers = set()
    for v in _video_entries(w):
        anchor, provider = _video_facade(w, v)
        if anchor:
            facades.append((v, anchor))
            providers.add(provider)
    if len(facades) == 1:
        v, anchor = facades[0]
        provider = providers.pop()
        if provider == "YouTube":
            note = "A short film of this painting in progress, on YouTube. It plays here."
        else:
            # Instagram embeds do not autoplay: one tap loads the player,
            # a second tap on its play button plays the reel. The note says
            # "about" because not every Instagram video is in-progress
            # footage (e.g. the Channel 3 set video on Welcome to AZ).
            note = "A short film about this painting, on Instagram. Tap the thumbnail to load it, then tap play."
        parts.append(
            f'<h2>Watch it come to life</h2>'
            f'{anchor}'
            f'<p class="video-note">{note}</p>')
    elif facades:
        parts.append('<h2>Watch it come to life</h2>')
        for v, anchor in facades:
            if v.get("label"):
                parts.append(f'<p class="video-note">{html.escape(v["label"])}</p>')
            parts.append(anchor)
        names = " and ".join(sorted(providers))
        n = len(facades)
        word = "film" if n == 1 else "films"
        if providers == {"YouTube"}:
            tail = "They play here."
        else:
            tail = "Tap a thumbnail to load one, then tap play."
        parts.append(
            f'<p class="video-note">{n} short {word} of this painting in progress, on {names}. {tail}</p>')
    if not parts:
        return ""
    return '<section class="artwork-media" aria-label="More of this painting">\n' + "\n".join(parts) + "\n</section>"


def progress_section(w):
    """A photo strip that shows how the painting grew, earliest first.
    Empty when the work has no progress photos. The grid reuses the
    gallery grid class and the framed-photo figure style, so no CSS
    change is needed."""
    photos = w.get("progress_photos")
    if not photos:
        return ""
    parts = ['<section class="artwork-media" aria-label="How this painting grew">',
             "<h2>How it grew</h2>",
             '<p class="video-note">From the first sketch to nearly finished. '
             'The easel shots show the panel&rsquo;s real size.</p>',
             '<div class="gallery">']
    for p in photos:
        parts.append(
            f'<figure class="framed-photo">'
            f'<img src="{html.escape(p["image"])}" alt="{html.escape(p["caption"])}" loading="lazy">'
            f'<figcaption>{html.escape(p["caption"])}</figcaption></figure>')
    parts.append("</div>")
    parts.append("</section>")
    return "\n".join(parts)


def meta_description(title, medium, size_bits, desc):
    """Search-result description: at most 155 characters, cut at a word
    boundary with an ellipsis when shortened. Inputs are already
    HTML-escaped; the cut falls on a space, so no entity is split."""
    text = f"{title} — original {medium} by Joshua Patrick Gridley{size_bits}. {desc}"
    if len(text) <= 155:
        return text
    cut = text[:154].rsplit(" ", 1)[0]
    return cut + "…"


GALLERY_NAMES = {"oil": "Oil", "acrylics": "Acrylics", "gouache": "Gouache", "mixed-media": "Mixed Media"}


def page(w, prev_w, next_w):
    title = html.escape(w["title"])
    desc = html.escape(w["description"])
    dims = dims_text(w)
    size_bits = f", {dims}" if w.get("width") and w.get("height") else ""
    shop = html.escape(w.get("shop_url") or "https://joshatorium.com")
    # Buy button: only for works with a Stripe payment link (available and
    # priced). Sold and price-to-decide works keep Enquire only.
    buy_url = w.get("buy_url")
    buy_button = (
        f'<a class="btn" href="{html.escape(buy_url)}" target="_blank" rel="noopener">Buy this painting</a>\n          '
        if buy_url
        else ""
    )
    # The progress section is appended only when the work has progress
    # photos, so every other page stays byte-identical.
    progress = progress_section(w)
    media_block = media_section(w) + (f"\n{progress}" if progress else "")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — Gridley.art</title>
  <meta name="description" content="{meta_description(title, html.escape(w['medium'].lower()), size_bits, desc)}">
  <link rel="canonical" href="{BASE}/artwork-{w['id']}.html">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title} — Gridley.art">
  <meta property="og:description" content="{title} — original {html.escape(w['medium'].lower())} by Joshua Patrick Gridley{size_bits}.">
  <meta property="og:url" content="{BASE}/artwork-{w['id']}.html">
  <meta property="og:site_name" content="Gridley.art">
{og_image(w)}  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title} — Gridley.art">
  <meta name="twitter:description" content="Original {html.escape(w['medium'].lower())} by Joshua Patrick Gridley{size_bits}.">
  <script type="application/ld+json">
{json_ld(w)}
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css?v=20261129-reels">
  <link rel="icon" href="favicon.ico">
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <a class="wordmark" href="index.html"><img src="images/gridley-logo.png" alt="Gridley.art" width="900" height="185"></a>
      <nav class="nav" aria-label="Main navigation">
        <a href="about.html">About</a>
        <a href="https://joshatorium.com">Shop</a>
        <a href="contact.html">Contact</a>
      </nav>
    </div>
  </header>
  <main class="section wrap">
    <div class="artwork-layout">
      <div>
        {art_visual(w)}
      </div>
      <div>
        <p class="eyebrow">Original {html.escape(w['medium'].lower())}</p>
        <h1>{title}</h1>
        <dl class="wall-label">
          <dt>Medium</dt><dd>{html.escape(w['medium'])}</dd>
          <dt>Size</dt><dd>{dims}</dd>
        </dl>
        {status_html(w)}
        <p>{desc}</p>
        <div class="actions">
          {buy_button}<a class="btn" href="contact.html?work={quote_plus(w['title'])}">Enquire about this work</a>
          <a class="btn btn-ghost" href="{shop}">Shop prints &amp; merchandise</a>
        </div>
      </div>
    </div>
{story_section(w)}
{media_block}
    <nav class="pager" aria-label="More works">
      <a href="artwork-{prev_w['id']}.html"><span class="pager-label">Previous work</span>← {html.escape(prev_w['title'])}</a>
      <a href="gallery-{w.get('gallery', 'oil')}.html">All {GALLERY_NAMES.get(w.get('gallery', 'oil'), 'Oil')} works</a>
      <a href="artwork-{next_w['id']}.html"><span class="pager-label">Next work</span>{html.escape(next_w['title'])} →</a>
    </nav>
  </main>
  <footer class="site-footer">
    <div class="wrap">
      <div>
        <h2>Gridley.art</h2>
        <p class="small">Original paintings by Joshua Patrick Gridley. Love, Light, and Creativity.</p>
        <div class="actions"><a class="btn" href="index.html">View the galleries</a></div>
      </div>
      <div>
        <h3>Visit</h3>
        <ul>
          <li><a href="index.html">Galleries</a></li>
          <li><a href="about.html">About</a></li>
          <li><a href="contact.html">Contact</a></li>
        </ul>
      </div>
      <div>
        <h3>Elsewhere</h3>
        <ul>
          <li><a href="https://joshatorium.com">Shop prints &amp; merchandise</a></li>
          <li><a href="https://www.instagram.com/artbygridley/">Instagram — @artbygridley</a></li>
        </ul>
      </div>
      <p class="small footer-note">© Joshua Patrick Gridley. <a href="contact.html">Contact Joshua</a> to enquire about any work.</p>
    </div>
  </footer>
  <script src="site.js?v=20261129-reels" defer></script>
</body>
</html>
"""


def noscript_block(works):
    """Fallback list for visitors with JavaScript off. No prices, ever."""
    if not works:
        return ('      <noscript>\n'
                '        <p>No works in this gallery yet. See the <a href="gallery-oil.html">Oil gallery</a> or <a href="contact.html">contact Joshua</a>.</p>\n'
                '      </noscript>')
    lines = ['      <noscript>', '        <ul>']
    for w in works:
        bits = [dims_text(w)]
        if w["status"] == "sold":
            bits.append("Sold")
        lines.append(f'          <li><a href="artwork-{w["id"]}.html">{html.escape(w["title"])}</a> — {", ".join(bits)}</li>')
    lines += ['        </ul>', '      </noscript>']
    return "\n".join(lines)


def main():
    data = json.loads((ROOT / "artworks.json").read_text())
    works = data["works"]
    # Previous/next stay inside the same gallery (wrapping within it), so a
    # reader browsing Oil never lands in Mixed Media (audit, 2026-11-28).
    by_gallery = {}
    for w in works:
        by_gallery.setdefault(w["gallery"], []).append(w)
    for w in works:
        gal = by_gallery[w["gallery"]]
        i = gal.index(w)
        prev_w = gal[i - 1]
        next_w = gal[(i + 1) % len(gal)]
        (ROOT / f"artwork-{w['id']}.html").write_text(page(w, prev_w, next_w))
        print(f"wrote artwork-{w['id']}.html")
    import re
    for slug in ("oil", "acrylics", "gouache", "mixed-media"):
        path = ROOT / f"gallery-{slug}.html"
        if not path.exists():
            continue
        t = path.read_text()
        t2, n = re.subn(r"      <noscript>.*?</noscript>",
                        noscript_block([w for w in works if w["gallery"] == slug]),
                        t, count=1, flags=re.S)
        if n:
            path.write_text(t2)
            print(f"refreshed gallery-{slug}.html noscript list")
    urls = ["", "gallery-oil.html", "gallery-acrylics.html", "gallery-gouache.html", "gallery-mixed-media.html", "about.html", "contact.html"] + [f"artwork-{w['id']}.html" for w in works]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        pri = "1.0" if u == "" else "0.9" if u.startswith("artwork-") else "0.8" if u in ("about.html",) or u.startswith("gallery-") else "0.7"
        lines.append(f'  <url><loc>{BASE}/{u}</loc><changefreq>monthly</changefreq><priority>{pri}</priority></url>')
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n")
    print("wrote sitemap.xml")


if __name__ == "__main__":
    main()
