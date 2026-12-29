# Authoring a deck for the engine

## Project folder
```
project/
  deck.json
  theme.css          the look: designed fresh for every client
  part-1.html        slides for the first output file
  part-2.html        (one slides file per output file)
  fonts/*.woff2      referenced from theme.css with url(fonts/x.woff2)
  img/*              referenced with <img src="img/x.jpg"> or url(img/x.jpg); many photos: see photos.md
```
Relative `url()` and `<img src>` paths are embedded as data URIs by `build.py`. Never link a font or image from the internet; the files must open with Wi-Fi off. Fonts can usually be fetched from npm (`@fontsource-variable/<family>` or `@fontsource/<family>`).

## deck.json
```json
{"language": "English (India)",
 "files": [{"name": "Session 1", "title": "Session 1: Onboarding", "header": "Session 01 · Onboarding", "slides": "part-1.html"}]}
```
`name` is the output file name. `header` is the running label on every slide after the first (optional).

## theme.css
Loaded after the engine CSS and `assets/activities.css`, so it can override anything about the look. Must define:
```css
:root{--slide-bg:#...; --slide-ink:#...; --slide-font:'Family',sans-serif}
.hd2{...}   /* optional: restyle the running header */
```
Scope slide styles under `.s` or deck classes. Do not style `#app`, bare `body`, or bare `button` (the editor chrome uses them; write `.s button`). Slides are 1920x1080 px.

## Slides & Layout Archetypes
Each slide is one top-level `<section class="s ...">...</section>`. No nested `<section>`. Add your own layout classes after `s` (e.g. `s c` for centered, `s dark` for dark background).
- **Use the built-in archetypes in `assets/layouts.css` instead of inventing ad-hoc CSS grids:**
  - **Stat rows** (2–3 big numbers paired with muted explanations): `<div class="ly-stat-rows"><div><span class="num">~2 lakh</span><span class="desc">Explanation...</span></div></div>`
  - **Hero stat** (1 dominant number + 1 claim): `<div class="ly-stat-hero"><span class="num">42%</span><p class="desc">Explanation...</p></div>`
  - **Two-column cards**: `<div class="ly-2col"><div class="card"><h3>Left</h3><p>...</p></div><div class="card"><h3>Right</h3><p>...</p></div></div>`
  - **Editorial quote**: `<div class="ly-quote"><blockquote>...</blockquote><cite>...</cite></div>`
  - **4 numbered pillars**: `<div class="ly-pillars-4-num"><div class="pillar acc"><div><h3>Title</h3><p>Short copy</p></div><span class="num">01</span></div>...</div>` (use `.acc` or `.dk` on 1–2 pillars for contrast)
  - **Asymmetric bento**: `<div class="ly-bento-asymmetric"><div class="anchor"><h3>Hero</h3><p>...</p></div><div class="subgrid"><div class="card">...</div><div class="card">...</div></div></div>`
  - **Bottom-anchored title**: `<div class="ly-bottom-title"><div class="top-cards"><div class="card">...</div></div><div class="foot"><h2>Big title</h2><p>Sub</p></div></div>`
  - **Split stack**: `<div class="ly-split-stack"><div class="stack"><div class="card">...</div></div><div><h2>Title</h2><p>...</p></div></div>`
  - **KPI bento (2–4 cards)**: `<div class="ly-kpi-bento"><div class="kpi acc"><span class="num">94%</span><span class="lbl">1-line label</span></div>...</div>`
  - **Swiss section divider**: `<div class="ly-swiss-divider"><span class="num">01</span><div><h2>Section</h2><p>1-line intro</p></div></div>`
  - **Kicker & quiet source**: `<p class="k">Section kicker</p>` at top, `<p class="src">Source: ...</p>` at bottom.
- **One focal point per slide:** Avoid 3 equal-weight hero stats + a caveat paragraph on one slide. Keep flashcard backs (`.fa.bk`) concise (≤ 18 words) so text never clips.
- **Speaker notes:** Put caveats, disclaimers, and talking points inside `<aside class="notes">...</aside>` inside the `<section>` — `build.py` extracts them into Presenter View and strips them from the slide.

## Activities: required markup
The engine wires behaviour by class name. Keep the structure; style freely.

Bullets that appear one click at a time (`data-steps` = number of hidden steps):
```html
<section class="s" data-steps="2"><h2>Three things</h2>
<div class="bl"><div><b>First, visible</b></div><div data-s="1"><b>Second</b></div><div data-s="2"><b>Third</b></div></div></section>
```
Myth or fact (the bold word in `.ans` must match a vote label, followed by a full stop):
```html
<div class="myth"><div class="vote"><button>Myth</button><button>Fact</button></div>
<button class="rv">Reveal</button><div class="ans"><b>Myth.</b> Explanation.</div></div>
```
Reveal without a vote: the same, minus `.vote`.

Flashcards:
```html
<div class="fcs"><div class="fc"><div><div class="fa"><b>Front</b></div><div class="fa bk"><p>Back</p></div></div></div></div>
```
Sort / classify tiles (click shows the category):
```html
<div class="sorts"><button class="sort"><b>Item</b><span>Category</span></button></div>
```
Ranking (drag or arrows):
```html
<div class="rk"><div draggable="true"><i></i>Option A<span><button data-mv="-1" aria-label="Move up">↑</button><button data-mv="1" aria-label="Move down">↓</button></span></div></div>
```
Timer (`data-s` = seconds; Reset is added automatically):
```html
<div class="timer" data-s="300"><button class="tb">Start 5 min</button></div>
```
Bar rows, if used as `.bars > div` with a `<u>` bar and a numeric `<span>`, have their width recomputed from the number after an edit.

## Photos
For one or two logos or images, a plain `<img src="img/x.jpg">` is fine. For a folder of photos, or photos that must be matched to slides, use `<figure data-photo="img/x.jpg"></figure>` and read `photos.md`: the build then picks the layout, crops around the subject, checks contrast and compresses.

Do not use `data-photo` on an `<img>`: the engine uses that on the presenter-photo `<img>` to swap in the facilitator's picture.
