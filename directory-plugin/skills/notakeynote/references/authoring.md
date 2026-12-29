# Authoring a notakeynote Deck

## Output Structure
A built deck is a single self-contained `.html` file containing:
1. Embedded styling for the `1920x1080` stage, editor chrome, presenter view, activities, and style variables.
2. A JSON data block (`id="data"`) holding `{ title, file, header, language, slides: [{ html, notes }] }`.
3. Interactive presentation logic powering Normal editing, `+ New slide`, Undo/Redo, Slide Sorter, `F5` slideshow, `Alt+F5` Presenter View with synced Audience window, Pen/Laser/Black screen, Webcam PiP, and `Ctrl+S` save.

## Slides & Locked Archetypes
Each slide is one top-level `<section class="s ...">...</section>` (no nested `<section>`). Use these archetypes instead of ad-hoc grids:
- **Stat rows** (`ly-stat-rows`): 2–3 big `--accent` numbers (`num`) paired with concise explanations (`desc`).
- **Hero stat** (`ly-stat-hero`): 1 dominant number + 1 clear claim.
- **KPI bento** (`ly-kpi-bento`): 2–4 metrics inside rounded `.kpi` cards (`.kpi.acc` for the hero).
- **4 numbered pillars** (`ly-pillars-4-num`): 4 tall `.pillar` cards (`01`–`04`) with `.acc` / `.dk` contrast.
- **Asymmetric bento** (`ly-bento-asymmetric`): 1 large `.anchor` card + `.subgrid` of `.card`s.
- **Bottom-anchored title** (`ly-bottom-title`): `.top-cards` row + `.foot` with oversized `h2`.
- **Split stack** (`ly-split-stack`): `.stack` of horizontal cards + right headline.
- **Two-column cards** (`ly-2col`): 2 equal `.card`s for comparisons.
- **Editorial quote** (`ly-quote`): `blockquote` + `cite` with left accent bar.
- **Swiss divider** (`ly-swiss-divider`): giant `01`–`09` numeral + hairline rule + section `h2`.
- **Kicker & quiet source**: `<p class="k">` at top, `<p class="src">` at bottom.

## Interactive Activities
- **Progressive bullets** (`data-steps="N"` on `<section class="s">`): `<div class="bl"><div><b>First</b></div><div data-s="1"><b>Second</b></div></div>`
- **Myth or fact**: `<div class="myth"><div class="vote"><button>Myth</button><button>Fact</button></div><button class="rv">Reveal</button><div class="ans"><b>Myth.</b> Explanation.</div></div>`
- **Flashcards** (keep `.bk` under 18 words): `<div class="fcs"><div class="fc"><div><div class="fa"><b>Front</b></div><div class="fa bk"><p>Back</p></div></div></div></div>`
- **Sorting**: `<div class="sorts"><button class="sort"><b>Item</b><span>Category</span></button></div>`
- **Ranking**: `<div class="rk"><div draggable="true"><i></i>Option A<span><button data-mv="-1">↑</button><button data-mv="1">↓</button></span></div></div>`
- **Timer**: `<div class="timer" data-s="300"><button class="tb">Start 5 min</button></div>`
