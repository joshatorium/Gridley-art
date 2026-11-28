# Images — real photos

Real photos for all five works are in this folder. Each file below is
the web-optimized version served by the site: max 1600 px on the long
edge, JPEG quality 85, progressive. The full-size originals are kept
in `originals/` under the same clean names.

## Files served by the site (`artworks.json` → `image`)

| Work | File | Web size | Web bytes |
|---|---|---|---|
| Companions Journey to Red Rock | `companions-journey-to-red-rock.jpg` | 1200 × 1600 | 200,675 |
| Prismatic Dixie Mine | `prismatic-dixie-mine.jpg` | 1600 × 1200 | 214,012 |
| Golden Trail Through the Desert | `golden-trail-through-the-desert.jpg` | 1600 × 1200 | 216,213 |
| A World Awaits | `a-world-awaits.jpg` | 1600 × 1200 | 251,161 |
| Palo Verde Pathway (sold) | `palo-verde-pathway.jpg` | 1200 × 1600 | 205,576 |

## Sources — Google Drive

Downloaded 2026-11-28. For each work the largest / highest-resolution
copy on Drive was used. Where several copies were identical in size
and dimensions, the first listed was used.

| Work | Drive file used | Drive file id | Drive name | Original dimensions | Original bytes | Modified |
|---|---|---|---|---|---|---|
| Companions Journey to Red Rock | high-resolution master | `168LQjBT65bRor5ATDzaC-dP9-A3DK8wO` | `companions-journey-red-rock-spiritual-painting-gridley.jpg` | 5400 × 7200 | 18,117,715 | 2025-03-12 |
| Prismatic Dixie Mine | largest of 4 copies, all 1920 × 1440 | `1xwynR_rm0R0Z4d4Ia3QyKj-9zlj1e3wj` | `PrismaticDixieMine.jpg` | 1920 × 1440 | 2,562,623 | 2024-11-18 |
| Golden Trail Through the Desert | high-resolution master | `1J_8qqP1bqXaqBz9SG6C-n9X8sTQlBc4I` | `golden-trail-desert-fantasy-painting-gridley.jpg` | 8400 × 6300 | 35,596,707 | 2025-02-13 |
| A World Awaits | one of 3 identical copies, all 1920 × 1440 | `1f0YUtUcYFeZx8e1x5oJpPd0ZJMNR5K4P` | `AWorldAwaits.jpg` | 1920 × 1440 | 1,706,301 | 2024-12-12 |
| Palo Verde Pathway | one of 2 identical copies, both 1440 × 1920 | `104adCiXyTmY5DBchVECUdL8iklk1mERP` | `PaloVerdePathway.jpg` | 1440 × 1920 | 1,646,084 | 2025-03-12 |

Notes on copies not used:

- Companions: five smaller copies of `CompanionsJourneytoRedRock.jpg`
  (1440 × 1920, 1,677,808 bytes each) were not used.
- Prismatic: the other three `PrismaticDixieMine.jpg` copies are the
  same 1920 × 1440 image at 2,522,092 or 2,562,623 bytes. Other files
  with "Prismatic" in the name are different paintings.
- Golden Trail: five `GoldenTrailThroughtheDesert.jpg` copies
  (1920 × 1440, 2,681,335–2,711,218 bytes) were not used — the master
  above is far larger.
- A World Awaits: the other two copies are byte-identical.
- Palo Verde: the other copy is byte-identical. A different painting,
  `GoldenCanopy_The_Palo_Verde_Tree_in_Radiant_Splendor.jpg`, is not
  this work.

## Orientation note — settled 2026-11-28

Joshua confirmed the photos are right. The sizes in `artworks.json`
were swapped for three works on 2026-11-28: Companions is now
18 × 24 in (portrait), Prismatic is now 24 × 18 in (landscape), and
Golden Trail is now 24 × 18 in (landscape). A World Awaits
(24 × 18 in) and Palo Verde Pathway (18 × 24 in) were already right.
The old sizes came from the joshatorium.com listings. Do not change
them back without Joshua's say-so.

## How to replace a photo

1. Put the new full-size file in `originals/` under the clean name.
2. Make a web version at max 1600 px on the long edge, JPEG quality
   85, and save it here under the same clean name.
3. Run `python3 tools/generate.py` from the site folder.
4. Update the table above with the new Drive id, dimensions, and size.

## Deploy note

`originals/` holds about 59 MB (the Golden Trail master alone is
35.6 MB). Those files are an archive, not web files. Before pushing
to GitHub / deploying on Cloudflare Pages, decide whether to keep
`originals/` in the repo or move it out — a 35 MB file is a needless
part of a fast static deploy.
