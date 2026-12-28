# Photos: matching, layout, safeguards

Use this when the user supplies more than a handful of photos, or any photo that must land on a specific slide.

## 1. Prepare (always, before placing any photo)
```bash
python3 -I scripts/photos.py prepare <folder of original photos> <project>
```
- Copies each photo to `<project>/img/`, shrunk so the long edge is at most 2400 px (JPEG quality 82; screenshots and charts stay PNG). A 6000 px photo becomes a few hundred KB, so a deck with 80 photos still opens on an old laptop.
- Writes `img/photos.json`: size, orientation, kind (`photo` or `graphic`), brightness, focus point, duplicate marker, an empty `alt`.
- Writes numbered contact sheets to `<project>/_sheets/photos-N.png` (24 photos each, numbered, with file names).
- Finds faces with OpenCV when it is installed and sets the focus point on the face. Otherwise the focus stays at the centre.
- Unsupported files (HEIC, RAW, TIFF) are listed as SKIPPED. Ask the user to export them as JPEG.

Original files are never modified. Re-running keeps `alt` text, and keeps `focus` and `kind` for entries you mark `"manual": true`.

## 2. Look, describe, match
View every contact sheet (use Read on the PNG). For each photo, write one line into `alt` in `photos.json`: what is in it, in plain words ("Trainer at a whiteboard, three participants watching"). This is also the PDF and screen-reader text. If the subject is off-centre, set `focus` as `[x%, y%]` and `"manual": true`.

Match photos to slides in this order, and stop at the first that applies:
1. **File name names the slide** (`session2-governance-01.jpg`, `slide-14.jpg`, `intro-portrait.jpg`). Always wins.
2. **Slide topic matches what the photo shows.** Only when it is clear.
3. **Otherwise leave the photo unplaced.** Never put a photo on a slide only because it is free. List unplaced photos for the user. A slide that wants a photo and has none is also listed.

A generic photo ("people in a room") cannot be tied to a specific slide by looking. Say so; ask the user.

## 3. Place
In the slide HTML, put one empty figure per photo, using the name `photos.py` printed:
```html
<section class="s"><h2>Governance in practice</h2><p>Two lines of text.</p>
<figure data-photo="img/session2-governance-01.jpg"></figure></section>
```
`build.py` removes the figure and builds the layout. Do not write `<img>` for these yourself.

## 4. Layout is chosen from the photo
| Photo | Layout class | Result |
|---|---|---|
| 2 to 4 photos on the slide | `ph-grid` | Photos in a row under the text |
| Screenshot, chart, diagram (`kind: graphic`) | `ph-whole` | Shown whole, never cropped, beside the text |
| Under 1000 px wide | `ph-framed` | Small rounded photo beside the text |
| Wide (3:2 or wider) and at least 1920 px | `ph-full` | Full slide, dark layer, white text on top |
| Portrait (taller than 0.9) | `ph-split` | Photo fills one half, text the other |
| Other, 1400 px or more | `ph-split` | As above |
| Other, under 1400 px | `ph-framed` | As above |

On `ph-full` the dark layer is calculated from the photo's brightest areas so white text keeps at least 4:1 contrast. Check that slide by eye: a photo with a bright subject right behind the text can still read badly. If so, use `data-layout="split"`.

Overrides on the figure: `data-layout="full|split|framed|whole|grid"`, `data-side="left"` (photo on the left for split).
A slide with only a photo and no other content (no text) shows the photo alone.
More than 4 photos on one slide is refused. Split them over two slides, or make a gallery section.

## Themes restyle layouts, they do not change them
Which layout a photo gets is decided by the photo and is the same in every theme. How it looks (corner radius, borders, shadows, split padding, the colour of the dark layer on full-slide photos) comes from `theme.css`, which loads after `photos.css` and can override any of it. The four starting looks each ship a photo section at the end of `theme.css` (for example square outlined frames in `dot-matrix`, thick rounded borders with hard shadows in `year-in-review`). A new theme should add its own; without one, the defaults in `photos.css` apply.

Check a new theme with photos on one slide of each layout, including a full-slide photo, before building the deck.

## 5. Approve before the pilot
After placing, build and make one picture of the photo slides:
```bash
python3 -I scripts/contact.py <out>/<name>.html "<project>/_sheets/placement.png" --photos-only
```
Show it to the user with each slide and its file name. Fix swaps in a sentence, rebuild. Do this once per section, not per photo. Do not start the pilot until the pairing is approved.

## 6. What the build warns about (fix or tell the user)
- no alt text for a photo
- photo narrower than 1400 px used full-bleed or split ("will look soft")
- photo over 1.5 MB (re-run prepare)
- photos in `photos.json` used on no slide
- near-duplicates (a photo similar to another that is also used)

## Limits to state honestly
- Matching works from what Claude can see and read. Similar-looking photos, or photos with no caption or name, need the user to decide.
- Faces are found only if OpenCV is installed and the face is frontal. Check portrait crops on the contact sheet.
- Photos of identifiable people: ask whether the user has permission to show them. Do not use photos of children without the user confirming consent.
