#!/usr/bin/env python3
"""Build artworks.json from the Oils and Acrylics manifests.

Usage (from the site folder):
    python3 tools/build_artworks.py

Reads images/oils-manifest.json ({"works": [...]}),
images/acrylics-manifest.json ({"files": [...]}) and
images/gouache-manifest.json ({"files": [...]}), and writes artworks.json.

Rules, all from Joshua 2026-11-28:
- Oil gallery = the 33 works from the Oils Drive folder only (31 from
  2026-11-28, plus Awakening in Cosmic Waters and Lateralus, added 2026-11-29).
- Acrylics gallery = the Acrylics Drive folder, minus the mug and the
  Picasso Polaroid (flagged as not paintings, Joshua has not confirmed
  them). The Matisse Polaroid was also flagged, but Joshua confirmed it
  2026-11-29 and it is in (see CONFIRMED_PAINTINGS).
- Gouache gallery = the Gouache Drive folder (12 works, added 2026-11-28).
  Eight are Adventures Sparrow Ziggy works; they are different files from
  the Sparrow Ziggy works in Acrylics, so they are not duplicates.
- Mixed Media gallery = the Mixed Media Drive folder (3 works, added
  2026-11-28): The Primal Spark, The Birth of Light, Elemental Awakening.
- The five works first put on the site are ACRYLIC, not oil. They move to
  the Acrylics gallery with their corrected sizes kept; Palo Verde Pathway
  stays Sold (no sold price is shown on the site, per Joshua 2026-11-28).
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
    "Warriors Sunset Path": "Warrior's Sunset Path",
    "Rivers Wonder": "River's Wonder",
    "Superstition At Sunset": "Superstition at Sunset",
    "Adventures Sparrow Ziggy Saguaro Walk Arizona": "The Adventures of Sparrow & Ziggy: Saguaro Walk",
    "Adventures Sparrow Ziggy Prismatic Aspen Trees": "The Adventures of Sparrow & Ziggy: Aspen Trees",
    "Adventures Sparrow Ziggy Prismatic Sedona Views": "The Adventures of Sparrow & Ziggy: Sedona Views",
    "Adventures Sparrow Ziggy Prismatic Tonto National Forest": "The Adventures of Sparrow & Ziggy: Tonto National Forest",
    "Adventures Sparrow Ziggy the Rim Arizona": "The Adventures of Sparrow & Ziggy: The Rim",
    "Adventures Sparrow Ziggy Prismatic Horton Creek": "The Adventures of Sparrow & Ziggy: Horton Creek",
}

# Oil gallery order set by Joshua 2026-11-28. Works not listed here go after,
# in manifest order. Awakening in Cosmic Waters moved before ORL in Crimson,
# 2026-11-29 — the tail order below is now the full Oil order.
OIL_ORDER = [
    "Desert Jewel Bloom 1", "Desert Jewel Bloom 2", "Desert Jewel Bloom 3",
    "Welcome to AZ", "At the Edge of Light", "Warrior's Sunset Path",
    "Violet Wanderer", "Superstition at Sunset", "River's Wonder",
    "Bloom and Solitude", "Hillside Harmony", "Endless Expanse",
    "Endless Expanse 2", "Solitude in the Red Sands", "Boundless Spirit",
    "Whispers of the River", "Rustic Elegance", "The Gold", "The Summit",
    "Dawn Over Red Rock", "Golden Grazing", "Tom's Thumb", "Hike to the Vortex",
    "A Mountain's Secret", "Wild Horses", "Sunrise Over the Desert", "Lake Powell",
    "Breaking the Firmament Naked Rebirth", "Primal Crash Firmaments Fiery Birth",
    "Evolving Voyage", "Awakening in Cosmic Waters", "Lateralus", "ORL in Crimson",
]

# Known facts per work id: (width_in, height_in, medium, status, sold_price).
# Sizes and prices are added here only when Joshua gives them — never guessed.
# Sold works never carry a sold price here: Joshua decided 2026-11-28 that sold
# works show only "Sold". Sold prices live in his private records, not on the site.
# Sizes are stored as true (width, height) inches. The site displays them
# height by width. The inch sides follow the photo: the long side of the
# photo takes the larger number (Joshua, 2026-11-28 — his spoken order may
# have been height-first, so go by the image).
# Tuple: (width, height, medium, status, sold_price, price). Sold works
# never carry a sold price: sold prices live in Joshua's private records.
KNOWN_FACTS = {
    "reflecting-cathedral": (48, 24, "Acrylic on canvas", "available", None, 5760),
    "desert-jewel-bloom-1": (24, 30, "Oil on linen", "sold", None, None),
    "desert-jewel-bloom-2": (24, 30, "Oil on linen", "available", None, 8000),
    "desert-jewel-bloom-3": (24, 30, "Oil on linen", "available", None, 8000),
    "violet-wanderer": (24, 18, "Oil on linen", "sold", None, None),
    "endless-expanse": (16, 20, "Oil on linen", "sold", None, None),
    "solitude-in-the-red-sands": (16, 12, "Oil on linen", "sold", None, None),
    "endless-expanse-2": (20, 16, "Oil on linen", "sold", None, None),
    "rustic-elegance": (12, 16, "Oil on linen", "sold", None, None),
    "the-gold": (18, 24, "Oil on linen", "sold", None, None),
    "the-summit": (16, 20, "Oil on linen", "sold", None, None),
    "hike-to-the-vortex": (12, 16, "Oil on linen", "sold", None, None),
    "rivers-wonder": (18, 24, "Oil on linen", "available", None, 4000),
    "at-the-edge-of-light": (24, 30, "Oil on linen", "available", None, 8000),
    "boundless-spirit": (20, 16, "Oil on linen", "available", None, 1600),
    "hillside-harmony": (36, 24, "Oil on canvas", "available", None, 4400),
    "a-mountains-secret": (12, 16, "Oil on linen", "available", None, 1300),
    "whispers-of-the-river": (12, 16, "Oil on linen", "available", None, 1300),
    "dawn-over-red-rock": (36, 24, "Oil on linen", "available", None, 4400),
    "toms-thumb": (16, 12, "Oil on linen", "available", None, 1300),
    "bloom-and-solitude": (24, 18, "Oil on linen", "available", None, 4000),
    "evolving-voyage": (30, 24, "Oil on linen", "available", None, 6500),
    # Welcome to AZ — Joshua 2026-11-29: Oil on linen panel, 24"x18".
    # Photo is portrait, so width 18, height 24. Price $23,456 (Joshua,
    # 2026-11-29), changed to $25,000 on 2026-11-30 — his wife said
    # $23,456 is not professional.
    "welcome-to-az": (18, 24, "Oil on linen panel", "available", None, 25000),
    # Superstition at Sunset — Joshua 2026-11-29: Oils on canvas.
    # No size given yet. Price to decide.
    "superstition-at-sunset": (None, None, "Oil on canvas", "price_to_decide", None, None),
    # Awakening in Cosmic Waters — Joshua 2026-11-29: Oil on linen, 24"x36".
    # Photo is landscape, so width 36, height 24. Price $6,500 (Joshua,
    # 2026-11-29).
    "awakening-in-cosmic-waters": (36, 24, "Oil on linen", "available", None, 6500),
    # The Primal Spark — Joshua 2026-11-29: Mixed Media on Cold Press
    # Panel, 20"x16". Photo is portrait, so width 16, height 20.
    # Price to decide.
    "the-primal-spark": (16, 20, "Mixed Media on Cold Press Panel", "available", None, 1500),
    # The Birth of Light — Joshua 2026-11-29: Mixed Media on Cold Press
    # Panel, 20"x16". Photo is portrait, so width 16, height 20.
    # Price to decide.
    "the-birth-of-light": (16, 20, "Mixed Media on Cold Press Panel", "available", None, 1500),
    # Elemental Awakening — Joshua 2026-11-29: Mixed Media on Cold Press
    # Panel, 20"x16". Photo is portrait, so width 16, height 20.
    # Price to decide.
    "elemental-awakening": (16, 20, "Mixed Media on Cold Press Panel", "available", None, 1500),
    # Lateralus — Joshua 2026-11-29: Oil on linen, 36"x48". Photo is
    # landscape, so width 48, height 36. Commission painting — not for sale,
    # so it shows Sold. No price given.
    "lateralus": (48, 36, "Oil on linen", "sold", None, None),
    # ORL in Crimson — Joshua 2026-11-29: Oil on linen, 24"x18". Photo is
    # portrait, so width 18, height 24. Price to decide.
    "orl-in-crimson": (18, 24, "Oil on linen", "available", None, 4000),
    # Sunrise Over the Desert — Joshua 2026-11-29: sold. No size, medium,
    # or sold price given.
    "sunrise-over-the-desert": (None, None, "Oil painting", "sold", None, None),
    # Matisse Polaroid — Joshua 2026-11-29: Acrylic on wood panel, 24"x18",
    # SOLD. Photo is portrait, so width 18, height 24. No sold price given.
    "matisse-polaroid": (18, 24, "Acrylic on wood panel", "available", None, 2160),
    # Sonic Strokes jazz series — Joshua 2026-11-29: all 24"x18" acrylic on
    # canvas. Photos are portrait, so width 18, height 24. Prices to decide.
    "sonic-strokes-a-visual-jazz-experience": (18, 24, "Acrylic on canvas", "available", None, 2160),
    "sonic-strokes-a-visual-jazz-experience-sonny-rollins": (18, 24, "Acrylic on canvas", "available", None, 2160),
    "sonic-strokes-a-visual-jazz-experience-buddy-rich": (18, 24, "Acrylic on canvas", "available", None, 2160),
    # Chromatic trio — Joshua 2026-11-30. Mirage 12"x12" acrylic on canvas
    # $720; Peaks 24"x48" acrylic on canvas, sold, a commission; Horizons
    # 12"x12" acrylic on canvas $720. Photos: Mirage and Horizons square,
    # Peaks landscape (48 wide, 24 high).
    "chromatic-mirage": (12, 12, "Acrylic on canvas", "available", None, 720),
    "chromatic-peaks": (48, 24, "Acrylic on canvas", "sold", None, None),
    "crimson-horizons": (12, 12, "Acrylic on canvas", "available", None, 720),
    # Adventures Sparrow Ziggy acrylics — Joshua 2026-11-28: all 16x20
    # acrylic on canvas, $1,600. Photos are landscape, so width 20, height 16.
    "adventures-sparrow-ziggy-saguaro-walk-arizona": (20, 16, "Acrylic on canvas", "sold", None, None),
    "adventures-sparrow-ziggy-prismatic-aspen-trees": (20, 16, "Acrylic on canvas", "available", None, 1600),
    "adventures-sparrow-ziggy-prismatic-sedona-views": (20, 16, "Acrylic on canvas", "available", None, 1600),
    "adventures-sparrow-ziggy-prismatic-tonto-national-forest": (20, 16, "Acrylic on canvas", "available", None, 1600),
    "adventures-sparrow-ziggy-the-rim-arizona": (20, 16, "Acrylic on canvas", "available", None, 1600),
    "adventures-sparrow-ziggy-prismatic-horton-creek": (20, 16, "Acrylic on canvas", "available", None, 1600),
    # Saguaro Serenade — Joshua 2026-11-28: all 24x18. Photos are portrait,
    # so width 18, height 24. 1, 2, 3 are acrylic on wood panel and sold;
    # 4 is acrylic on canvas and sold; 5 and 6 are acrylic on canvas, $2,160.
    "saguaro-serenade-1": (18, 24, "Acrylic on wood panel", "sold", None, None),
    "saguaro-serenade-2": (18, 24, "Acrylic on wood panel", "sold", None, None),
    "saguaro-serenade-3": (18, 24, "Acrylic on wood panel", "sold", None, None),
    "saguaro-serenade-4": (18, 24, "Acrylic on canvas", "sold", None, None),
    "saguaro-serenade-5": (18, 24, "Acrylic on canvas", "available", None, 2160),
    "saguaro-serenade-6": (18, 24, "Acrylic on canvas", "available", None, 2160),
    # Horse with No Name — Joshua 2026-11-28: 24x18 acrylic on wood panel, sold.
    "horse-with-no-name": (18, 24, "Acrylic on wood panel", "sold", None, None),
    # The Great Tree and The Desert Highway — Joshua 2026-11-28: both 18x24
    # acrylic on wood panel, sold. Photos are landscape, so width 24, height 18.
    "the-great-tree": (24, 18, "Acrylic on wood panel", "sold", None, None),
    "the-desert-highway": (24, 18, "Acrylic on wood panel", "sold", None, None),
    # Sold, size and medium not yet given — Joshua 2026-11-28. The None size
    # keeps "Size to be added" on the page; the build stays reproducible.
    "desert-serenity": (None, None, "Acrylic painting", "sold", None, None),
    "red-mountain-bloom": (None, None, "Acrylic painting", "sold", None, None),
    "superstition-in-prismatic": (None, None, "Acrylic painting", "sold", None, None),
    "red-rock-in-prismatic-in-bloom": (None, None, "Acrylic painting", "sold", None, None),
    "prismatic-rider": (None, None, "Acrylic painting", "sold", None, None),
    "desert-dreamscapes-a-cowboys-odyssey": (None, None, "Acrylic painting", "sold", None, None),
    # Multi Colored Red Mountain — Joshua 2026-11-29: Acrylic on canvas,
    # 24"x48". Photo is landscape, so width 48, height 24. Price to decide.
    "multi-colored-red-mountain": (48, 24, "Acrylic on canvas", "available", None, 5760),
    # Desert Serenity 2 — Joshua 2026-11-29: Acrylic on canvas, 24"x48".
    # Photo is landscape, so width 48, height 24. Price to decide.
    "desert-serenity-2": (48, 24, "Acrylic on canvas", "available", None, 5760),
    # Prismatic Peaks — Joshua 2026-11-29: Acrylic on canvas, 24"x48".
    # Photo is landscape, so width 48, height 24. Price to decide.
    "prismatic-peaks": (48, 24, "Acrylic on canvas", "available", None, 5760),
    # Vortex of Wind, the Gnarled Tree — Joshua 2026-11-29: Acrylic on wood
    # panel, 24"x18". Photo is portrait, so width 18, height 24.
    # Price $2,160 (Joshua, 2026-11-29: all 24x18 and 18x24 acrylics $2,160).
    "vortex-of-wind-the-gnarled-tree": (18, 24, "Acrylic on wood panel", "available", None, 2160),
    # Monument Valley Majesty — Joshua 2026-11-29: Acrylic on canvas,
    # 12"x12". Photo is square, so width 12, height 12. Price $720 (Joshua,
    # 2026-11-29).
    "monument-valley-majesty": (12, 12, "Acrylic on canvas", "available", None, 720),
    # Natural Wonder — Joshua 2026-11-28: sold the same day it was added.
    # Size and medium not yet given.
    "natural-wonder": (None, None, "Acrylic painting", "sold", None, None),
    # Gouache — Joshua 2026-11-29: all 8"x10" on illustration board,
    # $400 each. Photos are landscape, so width 10, height 8.
    "adventures-sparrow-ziggy-aspen-trees": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-cliff-climb": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-desert-plains-craigs": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-flower-hill-sunset": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-horseshoe-bend": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-office-hours": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-saguaro-nation-forest": (10, 8, "Gouache on illustration board", "available", None, 400),
    "adventures-sparrow-ziggy-sedona-views": (10, 8, "Gouache on illustration board", "available", None, 400),
    "grand-tetons": (10, 8, "Gouache on illustration board", "available", None, 400),
    "lake-side-mountain-range": (10, 8, "Gouache on illustration board", "available", None, 400),
    "playa-del-carmen": (10, 8, "Gouache on illustration board", "available", None, 400),
    "red-mountain": (10, 8, "Gouache on illustration board", "available", None, 400),
    # 20x16 acrylics — Joshua 2026-11-29: The Test Before the Breakthrough
    # and The Architect of Progress are 20"x16" on canvas panel, $1,600;
    # Prismatic Ascent is 20"x16" acrylic on canvas, $1,600. Photos are
    # portrait, so width 16, height 20.
    "the-test-before-the-breakthrough-prismatic-camel-back-mountain": (16, 20, "Acrylic on canvas panel", "available", None, 1600),
    "the-architect-of-progress-prismatic-arizona-canyon": (16, 20, "Acrylic on canvas panel", "available", None, 1600),
    "prismatic-ascent": (16, 20, "Acrylic on canvas", "available", None, 1600),
}

# The five works first put on the site: id -> (width, height, status, sold_price)
FIVE = {
    "companions-journey-to-red-rock": (18, 24, "available", None, 2160),
    "prismatic-dixie-mine": (24, 18, "available", None, 2160),
    "golden-trail-through-the-desert": (24, 18, "available", None, 2160),
    "a-world-awaits": (24, 18, "available", None, 2160),
    "palo-verde-pathway": (18, 24, "sold", None, None),
}

# Per-work medium for the five, when Joshua has given one (2026-11-29:
# Companions Journey to Red Rock, Golden Trail Through the Desert,
# Prismatic Dixie Mine, and Palo Verde Pathway are on wood panel). The
# rest stay "Acrylic painting" until he says otherwise.
FIVE_MEDIUM = {
    "companions-journey-to-red-rock": "Acrylic on wood panel",
    "golden-trail-through-the-desert": "Acrylic on wood panel",
    "prismatic-dixie-mine": "Acrylic on wood panel",
    "palo-verde-pathway": "Acrylic on wood panel",
}

EXCLUDED_FLAGS = (
    "looks-like-merchandise-not-a-painting",
    "looks-like-photo-not-a-painting",
)

# Slugs Joshua has confirmed ARE paintings, even though their manifest flag
# says otherwise. Checked before EXCLUDED_FLAGS, so a confirmed work is
# never re-excluded by a manifest rebuild.
# Matisse Polaroid — Joshua 2026-11-29: add it to the Acrylics gallery.
CONFIRMED_PAINTINGS = {
    "matisse-polaroid",
}


# Extra media per work, from Joshua 2026-11-29. video_url is a single YouTube
# link (a Short or a normal video). videos is a list of one or more videos,
# each {"url", "label", "thumb"}: url is a YouTube or Instagram reel link,
# label is a short note in our own words, thumb is a local image in images/
# used as the facade thumbnail (Instagram thumbs are signed links that
# expire, so we host a copy). framed_image is a photo of the work framed,
# a path in images/, shown under the painting on the work's page.
MEDIA = {
    "desert-jewel-bloom-1": {
        "video_url": "https://youtube.com/shorts/geU-wbnRl9Q",
        "framed_image": "images/desert-jewel-bloom-inperson.jpg",
        "framed_caption": "Hanging with Desert Jewel Bloom 2 and 3.",
    },
    "desert-jewel-bloom-2": {
        "video_url": "https://youtube.com/shorts/hFrZ5PESJPg",
        "framed_image": "images/desert-jewel-bloom-inperson.jpg",
        "framed_caption": "Hanging with Desert Jewel Bloom 1 and 3.",
    },
    "desert-jewel-bloom-3": {
        "video_url": "https://youtube.com/shorts/7JOvkCoRyqM",
        "framed_image": "images/desert-jewel-bloom-inperson.jpg",
        "framed_caption": "Hanging with Desert Jewel Bloom 1 and 2.",
    },
    "at-the-edge-of-light": {
        "video_url": "https://youtube.com/shorts/iZqASF-75n4",
    },
    "adventures-sparrow-ziggy-prismatic-aspen-trees": {
        "video_url": "https://youtube.com/shorts/Z_hEsXwEaWI",
    },
    "awakening-in-cosmic-waters": {
        "video_url": "https://youtube.com/shorts/lQyCsnTCu-M",
    },
    "adventures-sparrow-ziggy-saguaro-walk-arizona": {
        "video_url": "https://youtube.com/shorts/W01iN74rq5I",
    },
    "the-architect-of-progress-prismatic-arizona-canyon": {
        "video_url": "https://youtube.com/shorts/3sjWdcvc67o",
    },
    "the-test-before-the-breakthrough-prismatic-camel-back-mountain": {
        "video_url": "https://youtube.com/shorts/fiK1cYQ_djs",
    },
    # Lateralus — Joshua 2026-11-29: four Instagram reels, a progress series
    # from April 2025 (early work, more progress, details, stars). Labels are
    # our own short notes, not the reel captions.
    "lateralus": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DI2UkgYTJVA/",
             "label": "Early progress — April 24, 2025",
             "thumb": "images/lateralus-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DI7DPP7T6n2/",
             "label": "More progress — April 26, 2025",
             "thumb": "images/lateralus-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/DJA1rzaPtOv/",
             "label": "Details and the orange reflection — April 28, 2025",
             "thumb": "images/lateralus-reel-3.jpg"},
            {"url": "https://www.instagram.com/reel/DJDSZ1xP4RB/",
             "label": "Working on the stars — April 29, 2025",
             "thumb": "images/lateralus-reel-4.jpg"},
        ],
    },
    # Chromatic Peaks — Joshua 2026-11-30: five Instagram reels, a progress
    # series, September 2023. All five have NO video_url in the Instagram
    # API response, so all five render as "Watch on Instagram" poster
    # links (same rule as the other 13 link-outs). Captions: Sep 16 "Working
    # on a new commission painting. Chromatic Red Rock and Four Peaks";
    # Sep 17 "More work in progress"; Sep 20 "Some more progress on this
    # commission"; Sep 21 "Still painting"; Sep 23 "Getting there".
    "chromatic-peaks": {
        "videos": [
            {"url": "https://www.instagram.com/reel/CxRSIKQvMYV/",
             "label": "The first outline — September 16, 2023",
             "thumb": "images/chromatic-peaks-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/CxUJ8_TrsS3/",
             "label": "More progress — September 17, 2023",
             "thumb": "images/chromatic-peaks-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/CxcI03jLwpj/",
             "label": "More progress — September 20, 2023",
             "thumb": "images/chromatic-peaks-reel-3.jpg"},
            {"url": "https://www.instagram.com/reel/Cxeqx_cr_da/",
             "label": "Still painting — September 21, 2023",
             "thumb": "images/chromatic-peaks-reel-4.jpg"},
            {"url": "https://www.instagram.com/reel/CxjXKEFP-sQ/",
             "label": "Nearly finished — September 23, 2023",
             "thumb": "images/chromatic-peaks-reel-5.jpg"},
        ],
    },
    # The Adventures of Sparrow & Ziggy: The Rim — Joshua 2026-11-29: one
    # Instagram reel, work in progress, July 18, 2025.
    "adventures-sparrow-ziggy-the-rim-arizona": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DMQxJXGhJvW/",
             "label": "Work in progress — July 18, 2025",
             "thumb": "images/sparrow-ziggy-rim-reel.jpg"},
        ],
    },
    # The Adventures of Sparrow & Ziggy: Horton Creek — Joshua 2026-11-29:
    # one Instagram reel, work in progress, July 22, 2025.
    "adventures-sparrow-ziggy-prismatic-horton-creek": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DMbXw7nystH/",
             "label": "Work in progress — July 22, 2025",
             "thumb": "images/sparrow-ziggy-horton-creek-reel.jpg"},
        ],
    },
    # Welcome to AZ — Joshua 2026-11-29: one Instagram reel from the
    # Channel 3 set in Phoenix, November 12, 2026. Welcome to AZ is one of
    # three paintings on display in the video. Plus seven progress photos
    # from the Instagram carousel of November 11, 2026, earliest first
    # (the carousel itself runs finished-first). Slide 1 of the carousel
    # is the finished painting, already the page's main photo, so it is
    # not repeated here.
    "welcome-to-az": {
        "videos": [
            {"url": "https://www.instagram.com/reel/Dfp-PyGAg-m/",
             "label": "On the Channel 3 set in Phoenix — November 12, 2026",
             "thumb": "images/welcome-to-az-reel.jpg"},
        ],
        "progress_photos": [
            {"image": "images/welcome-to-az-progress-1.jpg",
             "caption": "The first sketch — pencil on a pink ground."},
            {"image": "images/welcome-to-az-progress-2.jpg",
             "caption": "The figure takes shape in flesh tones."},
            {"image": "images/welcome-to-az-progress-3.jpg",
             "caption": "Warm color goes in — the figure and the saguaro."},
            {"image": "images/welcome-to-az-progress-4.jpg",
             "caption": "The pink ground gives way to blue-grey."},
            {"image": "images/welcome-to-az-progress-5.jpg",
             "caption": "More detail — the figure, the book, the saguaro."},
            {"image": "images/welcome-to-az-progress-6.jpg",
             "caption": "Nearly finished — the book takes color."},
            {"image": "images/welcome-to-az-progress-7.jpg",
             "caption": "Nearly finished — the book shows the Arizona flag."},
        ],
    },
    # Evolving Voyage — Joshua 2026-11-29: one Instagram reel, more
    # progress, June 5, 2025.
    "evolving-voyage": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DKiekjXS-i7/",
             "label": "More progress — June 5, 2025",
             "thumb": "images/evolving-voyage-reel.jpg"},
        ],
    },
    # Primal Crash Firmaments Fiery Birth — Joshua 2026-11-29: one
    # Instagram reel, work in progress, October 28, 2025.
    "primal-crash-firmaments-fiery-birth": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DQXxoOYDoyE/",
             "label": "Work in progress — October 28, 2025",
             "thumb": "images/primal-crash-reel.jpg"},
        ],
    },
    # Lake Powell — Joshua 2026-11-29: one Instagram reel, work in
    # progress, June 14, 2025.
    "lake-powell": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DK5u5pPPJwg/",
             "label": "Work in progress — June 14, 2025",
             "thumb": "images/lake-powell-reel.jpg"},
        ],
    },
    # The Primal Spark — Joshua 2026-11-29: one Instagram reel, work in
    # progress, April 16, 2025.
    "the-primal-spark": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DIh4hDCv73D/",
             "label": "Work in progress — April 16, 2025",
             "thumb": "images/primal-spark-reel.jpg"},
        ],
    },
    # The Birth of Light — Joshua 2026-11-29: one Instagram reel, work in
    # progress, April 15, 2025.
    "the-birth-of-light": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DIeQrCxJ2qe/",
             "label": "Work in progress — April 15, 2025",
             "thumb": "images/birth-of-light-reel.jpg"},
        ],
    },
    # Elemental Awakening — Joshua 2026-11-29: one Instagram reel, work
    # in progress, April 13, 2025.
    "elemental-awakening": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DIaQ0PXJFPI/",
             "label": "Work in progress — April 13, 2025",
             "thumb": "images/elemental-awakening-reel.jpg"},
        ],
    },
    # Warrior's Sunset Path — Joshua 2026-11-29: three Instagram reels, a
    # progress series from March 2025 (work in progress, more progress,
    # today's progress).
    "warriors-sunset-path": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DHUt0N7PL5u/",
             "label": "Work in progress — March 17, 2025",
             "thumb": "images/warriors-sunset-path-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DHZle5WSBgJ/",
             "label": "More progress — March 19, 2025",
             "thumb": "images/warriors-sunset-path-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/DHcbjPuRr0l/",
             "label": "Today's progress — March 20, 2025",
             "thumb": "images/warriors-sunset-path-reel-3.jpg"},
        ],
    },
    # Saguaro Serenade 6 — Joshua 2026-11-29: two Instagram reels, work
    # in progress, March 3 and 4, 2025.
    "saguaro-serenade-6": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DGwWVfTy-6x/",
             "label": "Work in progress — March 3, 2025",
             "thumb": "images/saguaro-serenade-6-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DGy1FRcS5sO/",
             "label": "More progress — March 4, 2025",
             "thumb": "images/saguaro-serenade-6-reel-2.jpg"},
        ],
    },
    # Saguaro Serenade 4 — Joshua 2026-11-29: one Instagram photo of the
    # painting framed and hanging (Feb 28, 2025) and one reel of Joshua
    # painting it (Feb 26, 2025).
    "saguaro-serenade-4": {
        "framed_image": "images/saguaro-serenade-4-framed.jpg",
        "framed_caption": "Framed and hanging.",
        "videos": [
            {"url": "https://www.instagram.com/reel/DGjlnliSa83/",
             "label": "Work in progress — February 26, 2025",
             "thumb": "images/saguaro-serenade-4-reel.jpg"},
        ],
    },
    # Saguaro Serenade 5 — Joshua 2026-11-29: two Instagram reels, work
    # in progress, February 27 and 28, 2025.
    "saguaro-serenade-5": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DGmK8euSjLe/",
             "label": "Work in progress — February 27, 2025",
             "thumb": "images/saguaro-serenade-5-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DGoFSpVSsrj/",
             "label": "More progress — February 28, 2025",
             "thumb": "images/saguaro-serenade-5-reel-2.jpg"},
        ],
    },
    # Saguaro Serenade 3 — Joshua 2026-11-29: one Instagram photo of the
    # painting hanging on the wall (Feb 11, 2025). The panel is unframed,
    # so the caption says so.
    "saguaro-serenade-3": {
        "framed_image": "images/saguaro-serenade-3-framed.jpg",
        "framed_caption": "Hanging on the wall.",
        "framed_alt": "Saguaro Serenade 3 — hanging on the wall",
    },
    # Saguaro Serenade 2 — Joshua 2026-11-29: one Instagram reel, work
    # in progress, February 5, 2025.
    "saguaro-serenade-2": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DFtnKpFPgl7/",
             "label": "Work in progress — February 5, 2025",
             "thumb": "images/saguaro-serenade-2-reel.jpg"},
        ],
    },
    # River's Wonder — Joshua 2026-11-29: four Instagram reels, a
    # progress series from January 30 to February 4, 2025 (starting
    # out, clouds, more progress, nearly finished).
    "rivers-wonder": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DFeR0ZoPIU4/",
             "label": "Starting out — January 30, 2025",
             "thumb": "images/rivers-wonder-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DFf85YRyeOe/",
             "label": "Clouds in progress — January 31, 2025",
             "thumb": "images/rivers-wonder-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/DFoT-Z9yYOB/",
             "label": "More progress — February 3, 2025",
             "thumb": "images/rivers-wonder-reel-3.jpg"},
            {"url": "https://www.instagram.com/reel/DFrDFPtPr8R/",
             "label": "Nearly finished — February 4, 2025",
             "thumb": "images/rivers-wonder-reel-4.jpg"},
        ],
    },
    # Superstition at Sunset — Joshua 2026-11-29: five Instagram reels,
    # a progress series from January 20 to 27, 2025 (starting out, more
    # progress, today's progress, the saguaro, nearly finished).
    "superstition-at-sunset": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DFEfRv2vlpO/",
             "label": "Starting out — January 20, 2025",
             "thumb": "images/superstition-at-sunset-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DFHR97yJ2Si/",
             "label": "More progress — January 21, 2025",
             "thumb": "images/superstition-at-sunset-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/DFJOZ-oSfas/",
             "label": "Today's progress — January 22, 2025",
             "thumb": "images/superstition-at-sunset-reel-3.jpg"},
            {"url": "https://www.instagram.com/reel/DFL0xyjSla5/",
             "label": "Painting the saguaro — January 23, 2025",
             "thumb": "images/superstition-at-sunset-reel-4.jpg"},
            {"url": "https://www.instagram.com/reel/DFWRnERyegR/",
             "label": "Nearly finished — January 27, 2025",
             "thumb": "images/superstition-at-sunset-reel-5.jpg"},
        ],
    },
    # Bloom and Solitude — Joshua 2026-11-29: three Instagram reels, a
    # progress series from January 16 to 20, 2025 (starting out, more
    # progress, more progress).
    "bloom-and-solitude": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DE5oHBwzp7d/",
             "label": "Starting out — January 16, 2025",
             "thumb": "images/bloom-and-solitude-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DE79y69SlbO/",
             "label": "More progress — January 17, 2025",
             "thumb": "images/bloom-and-solitude-reel-2.jpg"},
            {"url": "https://www.instagram.com/reel/DFDuHMDSQeX/",
             "label": "More progress — January 20, 2025",
             "thumb": "images/bloom-and-solitude-reel-3.jpg"},
        ],
    },
    # Matisse Polaroid — Joshua 2026-11-29: two Instagram reels, a progress
    # series from January 8 to 9, 2025 (work in progress, more progress),
    # plus a photo of the finished panel hanging on the wall (Jan 13, 2025).
    "matisse-polaroid": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DElaIXbS1iy/",
             "label": "Work in progress — January 8, 2025",
             "thumb": "images/matisse-polaroid-reel-1.jpg"},
            {"url": "https://www.instagram.com/reel/DEndkh8yxlC/",
             "label": "More progress — January 9, 2025",
             "thumb": "images/matisse-polaroid-reel-2.jpg"},
        ],
        "framed_image": "images/matisse-polaroid-framed.jpg",
        "framed_caption": "Hanging on the wall.",
        "framed_alt": "Matisse Polaroid — hanging on the wall",
    },
    # Hillside Harmony — Joshua 2026-11-29: one Instagram reel, January 3,
    # 2025 (work in progress, flowers in progress).
    "hillside-harmony": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DEXlLO3P4Vf/",
             "label": "Work in progress — January 3, 2025",
             "thumb": "images/hillside-harmony-reel-1.jpg"},
        ],
    },
    # ORL in Crimson — Joshua 2026-11-29: one Instagram reel, November 26,
    # 2024 (work in progress, bringing Omar of The Mars Volta to life).
    "orl-in-crimson": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DC2iPWxy5CK/",
             "label": "Work in progress — November 26, 2024",
             "thumb": "images/orl-in-crimson-reel-1.jpg"},
        ],
    },
    # Violet Wanderer — Joshua 2026-11-29: one Instagram reel, October 31,
    # 2024 (work in progress).
    "violet-wanderer": {
        "videos": [
            {"url": "https://www.instagram.com/reel/DBzVXixOM9f/",
             "label": "Work in progress — October 31, 2024",
             "thumb": "images/violet-wanderer-reel-1.jpg"},
        ],
    },
}


def apply_media(w):
    """Attach Joshua's extra media (video, framed photo) for a work, if any."""
    media = MEDIA.get(w["id"])
    if not media:
        return w
    w.update(media)
    return w


# Stories behind the paintings, in Joshua's own words. A story shows as
# "The story" under the painting. "commission": True adds a line that the
# work was a commission and that Joshua takes commissions.
STORIES = {
    # Lateralus — Joshua 2026-11-29: yes, add the story, and show that he
    # does commission work.
    "lateralus": {
        "text": "An interpretation of the Tool song “Lateralus” — the evolution of self, always trying to reach new levels — inspired by Genesis and God’s creation of everything.",
        "commission": True,
    },
    # Sonic Strokes jazz series — Joshua 2026-11-29: the same write-up for
    # all three paintings. ("In this paintings" fixed to "In these paintings".)
    "sonic-strokes-a-visual-jazz-experience": {
        "text": "Since high school, I’ve been captivated by the vivid visual stories hidden within the world of music. The dancing colors, the pulsing imagery — it’s a passion that’s driven me for years. In these paintings, I’ve poured my heart into translating the energy and essence of music onto the canvas.",
        "commission": False,
    },
    "sonic-strokes-a-visual-jazz-experience-sonny-rollins": {
        "text": "Since high school, I’ve been captivated by the vivid visual stories hidden within the world of music. The dancing colors, the pulsing imagery — it’s a passion that’s driven me for years. In these paintings, I’ve poured my heart into translating the energy and essence of music onto the canvas.",
        "commission": False,
    },
    "sonic-strokes-a-visual-jazz-experience-buddy-rich": {
        "text": "Since high school, I’ve been captivated by the vivid visual stories hidden within the world of music. The dancing colors, the pulsing imagery — it’s a passion that’s driven me for years. In these paintings, I’ve poured my heart into translating the energy and essence of music onto the canvas.",
        "commission": False,
    },
    # Chromatic Peaks — Joshua 2026-11-30: "This was a commission painting.
    # Note this." No story text given, so only the commission line shows.
    "chromatic-peaks": {
        "text": "",
        "commission": True,
    },
}


def apply_story(w):
    """Attach Joshua's story for a work, if any."""
    story = STORIES.get(w["id"])
    if not story:
        return w
    w["story"] = story
    return w


# Stripe payment links for the 21 sellable originals (available and priced).
# A Buy button shows on the artwork page only for works listed here. When a
# work sells, remove its line here (and mark it sold in KNOWN_FACTS) so the
# button goes away on the next rebuild.
BUY_LINKS = {
    "chromatic-mirage": "https://buy.stripe.com/4gM28sgCh7BD8Ox6HlbII0P",
    "crimson-horizons": "https://buy.stripe.com/28E5kEfyd2hj9SB5DhbII0Q",
    "sonic-strokes-a-visual-jazz-experience": "https://buy.stripe.com/6oU4gAadT7BDc0Jd5JbII0M",
    "sonic-strokes-a-visual-jazz-experience-sonny-rollins": "https://buy.stripe.com/bJeeVecm1g89aWFd5JbII0N",
    "sonic-strokes-a-visual-jazz-experience-buddy-rich": "https://buy.stripe.com/6oUbJ2adTe014yh7LpbII0O",
    "monument-valley-majesty": "https://buy.stripe.com/3cI14ogCh3lne8Rc1FbII00",
    "whispers-of-the-river": "https://buy.stripe.com/bJe9AUadT5tv6GpfdRbII01",
    "toms-thumb": "https://buy.stripe.com/3cIcN699PbRTfcVghVbII02",
    "a-mountains-secret": "https://buy.stripe.com/fZu00k99P6xz5Cl1n1bII03",
    "boundless-spirit": "https://buy.stripe.com/bJe00kcm1f455Cl3v9bII04",
    "adventures-sparrow-ziggy-prismatic-aspen-trees": "https://buy.stripe.com/00w7sM4Tzg896Gpd5JbII05",
    "adventures-sparrow-ziggy-prismatic-sedona-views": "https://buy.stripe.com/aFafZieu97BD1m57LpbII06",
    "adventures-sparrow-ziggy-prismatic-tonto-national-forest": "https://buy.stripe.com/cNi4gAeu9g893ud7LpbII07",
    "adventures-sparrow-ziggy-the-rim-arizona": "https://buy.stripe.com/8x200keu91df2q9d5JbII08",
    "adventures-sparrow-ziggy-prismatic-horton-creek": "https://buy.stripe.com/5kQ6oI4Tz3ln7Kt2r5bII09",
    "saguaro-serenade-6": "https://buy.stripe.com/28EfZieu97BD7KtaXBbII0a",
    "saguaro-serenade-5": "https://buy.stripe.com/14A28s2Lr7BD8Ox5DhbII0b",
    "rivers-wonder": "https://buy.stripe.com/bJecN61Hn9JLc0J7LpbII0c",
    "bloom-and-solitude": "https://buy.stripe.com/9B600k1Hn8FH0i16HlbII0d",
    "hillside-harmony": "https://buy.stripe.com/cNi4gA0Djg895Cle9NbII0e",
    "dawn-over-red-rock": "https://buy.stripe.com/6oU3cwgChf455Cle9NbII0f",
    "evolving-voyage": "https://buy.stripe.com/6oU8wQ1Hn6xz5Cld5JbII0g",
    "awakening-in-cosmic-waters": "https://buy.stripe.com/00wdRa5XD1dfd4N0iXbII0h",
    "desert-jewel-bloom-2": "https://buy.stripe.com/5kQ3cwadT3lnggZe9NbII0i",
    "desert-jewel-bloom-3": "https://buy.stripe.com/8x25kE5XD3ln4yh0iXbII0j",
    "at-the-edge-of-light": "https://buy.stripe.com/bJe6oI99P2hj4yhfdRbII0k",
    "the-primal-spark": "https://buy.stripe.com/6oUbJ24Tz5tv6Gpc1FbII0H",
    "the-birth-of-light": "https://buy.stripe.com/aFa28s99PaNP3udghVbII0I",
    "elemental-awakening": "https://buy.stripe.com/5kQ14o99PcVXaWFc1FbII0J",
    "orl-in-crimson": "https://buy.stripe.com/3cI14ofyd2hj8Oxe9NbII0K",
    "matisse-polaroid": "https://buy.stripe.com/aFa00k99PaNPd4NaXBbII0D",
    "the-test-before-the-breakthrough-prismatic-camel-back-mountain": "https://buy.stripe.com/fZucN6dq5g891m5aXBbII0E",
    "the-architect-of-progress-prismatic-arizona-canyon": "https://buy.stripe.com/eVq28s99P09b3ud4zdbII0F",
    "prismatic-ascent": "https://buy.stripe.com/9B66oIeu97BDc0J9TxbII0G",
    "companions-journey-to-red-rock": "https://buy.stripe.com/6oU9AUgCh8FHggZ3v9bII0l",
    "prismatic-dixie-mine": "https://buy.stripe.com/bJe7sMcm14pr0i12r5bII0m",
    "golden-trail-through-the-desert": "https://buy.stripe.com/dRmcN6bhX09b9SBghVbII0n",
    "a-world-awaits": "https://buy.stripe.com/fZu28s0Dj6xz1m53v9bII0o",
    "vortex-of-wind-the-gnarled-tree": "https://buy.stripe.com/bJeeVeeu94prc0JghVbII0p",
    "adventures-sparrow-ziggy-aspen-trees": "https://buy.stripe.com/eVq3cw5XD7BDe8R3v9bII0q",
    "adventures-sparrow-ziggy-cliff-climb": "https://buy.stripe.com/9B6bJ2bhXf453ud7LpbII0r",
    "adventures-sparrow-ziggy-desert-plains-craigs": "https://buy.stripe.com/aFabJ2bhX4pr7Kt7LpbII0s",
    "adventures-sparrow-ziggy-flower-hill-sunset": "https://buy.stripe.com/aFa9AUadT7BDc0J6HlbII0t",
    "adventures-sparrow-ziggy-horseshoe-bend": "https://buy.stripe.com/fZu5kEdq5bRTc0J9TxbII0u",
    "adventures-sparrow-ziggy-office-hours": "https://buy.stripe.com/3cIdRa2Lrf452q93v9bII0v",
    "adventures-sparrow-ziggy-saguaro-nation-forest": "https://buy.stripe.com/9B66oIfyd4pr4yh3v9bII0w",
    "adventures-sparrow-ziggy-sedona-views": "https://buy.stripe.com/8x24gAfyd3lnggZ5DhbII0x",
    "grand-tetons": "https://buy.stripe.com/fZu6oIeu92hj7Kt3v9bII0y",
    "lake-side-mountain-range": "https://buy.stripe.com/8x28wQ0Dj1df4yhd5JbII0z",
    "playa-del-carmen": "https://buy.stripe.com/bJecN63Pvf454yhghVbII0A",
    "red-mountain": "https://buy.stripe.com/cNi7sMdq5aNP3udfdRbII0B",
    "welcome-to-az": "https://buy.stripe.com/5kQcN6cm1cVX0i16HlbII0L",
}


def apply_buy(w):
    """Attach the Stripe payment link for a work, if it has one."""
    link = BUY_LINKS.get(w["id"])
    if not link:
        return w
    w["buy_url"] = link
    return w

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


def apply_facts(w):
    """Apply Joshua's known size/medium/price facts for a work, if any."""
    facts = KNOWN_FACTS.get(w["id"])
    if not facts:
        return w
    width, height, medium, status, sold, price = facts
    w.update({"width": width, "height": height, "medium": medium,
              "status": status, "sold_price": sold, "price": price})
    w["description"] = f"Original {medium.lower()} by Joshua Patrick Gridley."
    if status == "sold":
        w["description"] += " Sold."
    return w


def main():
    oils = json.loads((IMG / "oils-manifest.json").read_text())["works"]
    acrylics = json.loads((IMG / "acrylics-manifest.json").read_text())["files"]
    gouache = json.loads((IMG / "gouache-manifest.json").read_text())["files"]
    mixed_media = json.loads((IMG / "mixed-media-manifest.json").read_text())["files"]
    old = json.loads((ROOT / "artworks.json").read_text())
    old_by_id = {w["id"]: w for w in old["works"]}

    oil_works = []
    for e in oils:
        oil_works.append(apply_facts(work_from_manifest(e, "oil", "Oil painting",
                                        e["web_width"], e["web_height"])))
    # Joshua's Oil order first, then the rest in manifest order.
    order_index = {t: i for i, t in enumerate(OIL_ORDER)}
    oil_works.sort(key=lambda w: order_index.get(w["title"], len(order_index)))
    works = oil_works
    for e in acrylics:
        flag = e.get("flag") or ""
        if e["slug"] not in CONFIRMED_PAINTINGS and any(f in flag for f in EXCLUDED_FLAGS):
            print(f"excluded (flagged, not a painting): {e['proposed_title']}")
            continue
        if e["slug"] in FIVE:
            # The five: keep their existing entry, move to Acrylics.
            w = dict(old_by_id[e["slug"]])
            width, height, status, sold, price = FIVE[e["slug"]]
            medium = FIVE_MEDIUM.get(e["slug"], "Acrylic painting")
            w.update({
                "medium": medium,
                "gallery": "acrylics",
                "width": width,
                "height": height,
                "status": status,
                "sold_price": sold,
                "price": price,
                "description": f"Original {medium.lower()} by Joshua Patrick Gridley."
                               + (" Sold." if status == "sold" else ""),
                "photo_width": e["pixel_width"],
                "photo_height": e["pixel_height"],
            })
            works.append(w)
            print(f"moved to Acrylics: {w['title']}")
        else:
            works.append(apply_facts(work_from_manifest(e, "acrylics", "Acrylic painting",
                                            e["pixel_width"], e["pixel_height"])))
    for e in gouache:
        flag = e.get("flag") or ""
        if e["slug"] not in CONFIRMED_PAINTINGS and any(f in flag for f in EXCLUDED_FLAGS):
            print(f"excluded (flagged, not a painting): {e['proposed_title']}")
            continue
        works.append(apply_facts(work_from_manifest(e, "gouache", "Gouache painting",
                                        e["pixel_width"], e["pixel_height"])))
    for e in mixed_media:
        flag = e.get("flag") or ""
        if e["slug"] not in CONFIRMED_PAINTINGS and any(f in flag for f in EXCLUDED_FLAGS):
            print(f"excluded (flagged, not a painting): {e['proposed_title']}")
            continue
        works.append(apply_facts(work_from_manifest(e, "mixed-media", "Mixed media painting",
                                        e["pixel_width"], e["pixel_height"])))

    data = {
        "_note": "The single file to edit to add or change a work. Set \"gallery\" to oil, acrylics, gouache or mixed-media. Sizes and prices for the 2026-11-28 batch are to be added later — never guess them. Palo Verde Pathway is the only sold work.",
        "works": [apply_story(apply_media(apply_buy(w))) for w in works],
        "galleries": old["galleries"],
    }
    (ROOT / "artworks.json").write_text(json.dumps(data, indent=2) + "\n")
    n_oil = sum(1 for w in works if w["gallery"] == "oil")
    n_acr = sum(1 for w in works if w["gallery"] == "acrylics")
    n_gou = sum(1 for w in works if w["gallery"] == "gouache")
    n_mix = sum(1 for w in works if w["gallery"] == "mixed-media")
    print(f"wrote artworks.json: {len(works)} works ({n_oil} Oil, {n_acr} Acrylics, {n_gou} Gouache, {n_mix} Mixed Media)")
    missing_size = [w["title"] for w in works if w["width"] is None]
    print(f"works without an inch size yet: {len(missing_size)}")


if __name__ == "__main__":
    main()
