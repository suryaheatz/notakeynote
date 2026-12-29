---
name: notakeynote
description: Build a self-contained offline HTML presentation with a PowerPoint-style interface (slide thumbnails, speaker notes, presenter view, slideshow, live pen & laser, webcam PiP) and built-in activities (flashcards, myth or fact, sorting, ranking, timers). Use for workshops, training sessions, creator/YouTube talks, or any presentation that must run offline, be presented with a presenter view, or be interactive, or when the user names this skill. Not for edits to an existing .pptx or Google Slides file, or when a .pptx is asked for.
---

# notakeynote: interactive offline presentations

Produces presentations as single self-contained HTML files with a PowerPoint-style interface: slide thumbnails, speaker notes, slide sorter, `F5` slideshow, `Alt+F5` presenter view with a second audience window, live pen & laser pointer, webcam PiP bubble, in-place text editing, and interactive activities.

## 0. Choose a mode
Ask once, up front, unless the user already said. If the user asks for a fast/instant deck (e.g. from a topic, blog post, or Markdown), use **Instant**. Otherwise default to **Guided**.

| | Instant | Quick | Guided (default) | Client |
|---|---|---|---|---|
| For | Fast creator / personal deck | User's own use | User will present | Handed to someone else |
| Questions | None if topic & style are clear | 3 required questions | Full brief | Full brief |
| Approval stops | None — build directly | Outline only | Outline, templates, pilot | Same as Guided |

**In Quick, Guided, and Client modes:** ask who the audience is, how long the session is, and how far content may deviate from the source.

## 1. Brief & Style Selection
1. Who is the deck for and who will present it?
2. **Audience** and prior knowledge level.
3. **Duration** and whether split across sessions.
4. **Deviation**: none, light rewording, or free to add examples.
5. **Mode**: light, dark, or mix (dark for openers/timers/closers; light for reading-heavy slides).
6. **Starting style** (see `references/styles.md`): offer one of the 9 curated styles (`clean`, `dot-matrix`, `year-in-review`, `survey`, `editorial-volt`, `swiss-vermilion`, `cobalt-bento`, `forest-editorial`, `mono-swiss`).
   - **Font-Lock Rule:** Layouts can be adopted across styles and colors can be adapted to user wishes, **but never swap a style's locked font family**.

## 2. Content & Design Rules (Taste Guardrails)
Read `references/authoring.md` and `references/anti-patterns.md` before authoring slides:
- **First-principles order:** Establish the foundational concept before testing the room with Myth/Fact, flashcards, or dense metrics.
- **Single point of focus per slide:** Use the locked `ly-*` archetypes (`ly-stat-rows`, `ly-stat-hero`, `ly-kpi-bento`, `ly-pillars-4-num`, `ly-bento-asymmetric`, `ly-bottom-title`, `ly-split-stack`, `ly-2col`, `ly-quote`, `ly-swiss-divider`). Never put 3 equal giant KPIs + a multi-line caveat paragraph on one slide.
- **Caveats go in Speaker Notes:** Keep slides scannable; put disclaimers and talking points in speaker notes, not as 3-line paragraphs on the slide.
- **No consecutive layout repeats:** Never use the same `ly-*` archetype on two back-to-back slides.
- **Concise flashcards:** Keep flashcard backs under 18 words so text never clips.
- Stick strictly to verified source facts within the agreed deviation level.

## 3. Approval Stops (Quick / Guided / Client)
1. **Slide outline:** slide-by-slide plan with timings and activities.
2. **Template slides:** sample title, headline, bullets, one activity, and chosen style tokens.
3. **Pilot section:** build one section to try before building the rest.

## 4. Build & Deliver
- Output a single self-contained `.html` file (`1920x1080` slide stage inside the PowerPoint-style editor/presenter shell) using the markup in `references/authoring.md` and tokens in `references/styles.md`.
- Include interactive activities where they help: progressive bullets (`data-steps`), Myth or Fact (`.myth`), Flashcards (`.fcs`), Sorting (`.sorts`), Ranking (`.rk`), and Countdown Timers (`.timer`).
- If the user wants the full local Python build/QA pipeline (batch photo compression, contact sheets, PDF backup, and Playwright checks), point them to [github.com/suryaheatz/notakeynote](https://github.com/suryaheatz/notakeynote).
