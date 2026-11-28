#!/usr/bin/env python3
"""Build artworks.json from the Oils and Acrylics manifests.

Usage (from the site folder):
    python3 tools/build_artworks.py

Reads images/oils-manifest.json ({"works": [...]}) and
images/acrylics-manifest.json ({"files": [...]}), and writes artworks.json.

Rules, all from Joshua 2026-11-28:
- Oil gallery = the 31 works from the Oils Drive folder only.
- Acrylics gallery = the Acrylics Drive folder, minus the mug and the two
  Polaroids (flagged as not paintings, Joshua has not confirmed them).
- The five works first put on the site are ACRYLIC, not oil. They move to
  the Acrylics gallery with their corrected sizes kept; Palo Verde Pathway
  stays Sold for $2,500.
- Titles fixed per Joshua: "Tom's Thumb", "A Mountain's Secret".
- "At the Edge of Light" is an oil original on gridley.art; its limited
  edition lives on joshatorium.com only and is NOT listed here.
- Sizes and prices are NOT yet known for the new works. They are left as
  null (width/height) and price_to_decide, and added later — never guessed.
  photo_width/photo_height (web pixels) carry the orientation so the page
  and gallery can frame the photo without an inch size.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"

TITLE_FIXES = {
    "Toms Thumb": "Tom's Thumb",
    "A Mountains Secret": "A Mountain's Secret",
}

# The five works first put on the site: id -> (width, height, status, sold_price)
FIVE = {
    "companions-journey-to-red-rock": (18, 24, "price_to_decide", None),
    "prismatic-dixie-mine": (24, 18, "price_to_decide", None),
    "golden-trail-through-the-desert": (24, 18, "price_to_decide", None),
    "a-world-awaits": (24, 18, "price_to_decide", None),
    "palo-verde-pathway": (18, 24, "sold", 2500),
}

EXCLUDED_FLAGS = (
    "looks-like-merchandise-not-a-painting",
    "looks-like-photo-not-a-painting",
)


def fix_title(t):
    return TITLE_FIXES.get(t, t)


def work_from_manifest(e, gallery, medium, photo_w, photo_h):
    title = fix_title(e["proposed_title"])
    return {
        "description": f"Original {medium.lower()} by Joshua Patrick Gridley.",
        "height": None,
        "id": e["slug"],
        "image": f"images/{e['web_filename']}",
        "medium": medium,
        "price": None,
        "photo_width": photo_w,
        "photo_height": photo_h,
        "shop_url": "https://joshatorium.com",
        "sold_price": None,
        "status": "price_to_decide",
        "title": title,
        "width": None,
        "gallery": gallery,
    }


def main():
    oils = json.loads((IMG / "oils-manifest.json").read_text())["works"]
    acrylics = json.loads((IMG / "acrylics-manifest.json").read_text())["files"]
    old = json.loads((ROOT / "artworks.json").read_text())
    old_by_id = {w["id"]: w for w in old["works"]}

    works = []
    for e in oils:
        works.append(work_from_manifest(e, "oil", "Oil painting",
                                        e["web_width"], e["web_height"]))
    for e in acrylics:
        flag = e.get("flag") or ""
        if any(f in flag for f in EXCLUDED_FLAGS):
            print(f"excluded (flagged, not a painting): {e['proposed_title']}")
            continue
        if e["slug"] in FIVE:
            # The five: keep their existing entry, move to Acrylics.
            w = dict(old_by_id[e["slug"]])
            width, height, status, sold = FIVE[e["slug"]]
            w.update({
                "medium": "Acrylic painting",
                "gallery": "acrylics",
                "width": width,
                "height": height,
                "status": status,
                "sold_price": sold,
                "description": "Original acrylic painting by Joshua Patrick Gridley."
                               + (" Sold." if status == "sold" else ""),
                "photo_width": e["pixel_width"],
                "photo_height": e["pixel_height"],
            })
            works.append(w)
            print(f"moved to Acrylics: {w['title']}")
        else:
            works.append(work_from_manifest(e, "acrylics", "Acrylic painting",
                                            e["pixel_width"], e["pixel_height"]))

    data = {
        "_note": "The single file to edit to add or change a work. Set \"gallery\" to oil, acrylics, gouache or mixed-media. Sizes and prices for the 2026-11-28 batch are to be added later — never guess them. Palo Verde Pathway is the only sold work.",
        "works": works,
        "galleries": old["galleries"],
    }
    (ROOT / "artworks.json").write_text(json.dumps(data, indent=2) + "\n")
    n_oil = sum(1 for w in works if w["gallery"] == "oil")
    n_acr = sum(1 for w in works if w["gallery"] == "acrylics")
    print(f"wrote artworks.json: {len(works)} works ({n_oil} Oil, {n_acr} Acrylics)")
    missing_size = [w["title"] for w in works if w["width"] is None]
    print(f"works without an inch size yet: {len(missing_size)}")


if __name__ == "__main__":
    main()
