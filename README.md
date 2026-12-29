# notakeynote

**The free, MIT-licensed, 100% offline PowerPoint & Google Slides alternative.**  
One self-contained `.html` file per presentation — fonts, photos, editor, presenter view, and interactive activities all bundled inside. Double-click to open with Wi-Fi off.

> **Try it in your browser (no install):** Enable GitHub Pages from `docs/` (`https://suryaheatz.github.io/notakeynote/`) or open [`docs/index.html`](docs/index.html) directly.

![Four starting looks](docs/four-styles.png)

## Why creators, educators, and teams use it
- **Zero subscriptions, zero cloud, zero lock-in:** MIT licensed. Your deck is a single `.html` file that opens in any modern browser today or 10 years from now.
- **PowerPoint's mental model:** Slide thumbnails, speaker notes, slide sorter, `F5` full-screen slideshow, and `Alt+F5` **Presenter View** (next slide, resizable notes, session clock, and a second Audience window that auto-detects your projector).
- **Live Pen, Laser Pointer & Black Screen:** Draw on slides or use a laser pointer — synced live to the projector window. Press `B` for black screen, `G` for slide grid, or type a slide number + `Enter` to jump.
- **Built-in Webcam Bubble (PiP):** Toggle a draggable circular speaker camera right inside Slideshow or Presenter mode for Loom-free course & YouTube recording.
- **Editable in place:** Click any text to edit, `+ New slide` (Title, Bullets, Code block, Flashcards), duplicate, delete, drag-and-drop reorder, 100-step Undo/Redo, and press `Ctrl+S` to save directly back over the `.html` file.
- **Interactive Activities (synced across both windows):** Flashcards, Myth or Fact voting, Sorting tiles, Drag-and-drop Ranking, Countdown Timers, and step-by-step progressive bullets.
- **Smart Photo Handling:** Give it a folder of photos — it compresses 6000 px originals to a few hundred KB, generates numbered contact sheets, picks the layout (`full`, `split`, `framed`, `whole`, `grid`), checks text contrast, and optionally crops around faces.
- **Use with AI *or* straight from Markdown:** Works as a Claude plugin (with **Instant** creator mode, **Quick**, **Guided**, and **Client** modes) or standalone via `md2deck.py` with zero AI required.

![Editing view](docs/editing-view.png)
![Presenter view](docs/presenter-view.png)

---

## Install (Claude Plugin)
**In Claude (web or desktop):** Customize → Plugins → Add → Add marketplace → enter `suryaheatz/notakeynote`, then install **notakeynote**.

**In Claude Code:**
```bash
/plugin marketplace add suryaheatz/notakeynote
/plugin install notakeynote@suryaheatz
```

## Use it with AI
Ask in plain words:
- *"Turn this blog post into an interactive deck with flashcards and a dark dot-matrix look."* (uses **Instant** mode)
- *"Build a 3-hour workshop deck from this document. It must work offline and have a presenter view."* (uses **Guided** mode)
- *"Make an interactive training deck for new hires, with a myth-or-fact round and a client handoff zip."* (uses **Client** mode)

### Four modes
| | Instant | Quick | Guided (default) | Client |
|---|---|---|---|---|
| **For** | Fast creator / personal deck | Your own use | You will present | Someone else will present |
| **Approval stops** | None (build & test) | Outline | Outline, templates, photos, pilot | Same |
| **Handoff kit & backup PDF** | No | No | Offered | Yes |

### Nine starting looks (with locked SIL OFL fonts)
- **Classic 4:** `clean` (Inter), `dot-matrix` (Doto), `year-in-review` (Figtree), `survey` (Nunito Sans).
- **5 Collage-Trained Styles (from `taste/`):** `editorial-volt` (Space Grotesk), `swiss-vermilion` (DM Sans), `cobalt-bento` (Plus Jakarta Sans), `forest-editorial` (Figtree), `mono-swiss` (Inter).

*(Layouts can be mixed and colors adapted, while each style keeps its paired OFL font.)*

## Use with Gemini, Antigravity, Cursor, or ChatGPT
- **Antigravity / Gemini CLI / Cursor / Codex:** `skills/notakeynote/SKILL.md` and `skills/taste-trainer/SKILL.md` follow the open Agent Skills standard — copy or point your agent's skills folder to `skills/notakeynote/`.
- **ChatGPT / Gemini Web:** Web chat apps don't install `.claude-plugin` marketplaces natively, so either ask ChatGPT/Gemini to write a `---`-separated Markdown deck with `Note:` speaker notes and build it locally with `md2deck.py`, or attach `skills/notakeynote/` to a Custom GPT / Gem with Python enabled.

---

## Use it without AI (Markdown → Offline HTML)
Separate slides with `---` and add speaker notes with `Note:`:
```bash
python3 -I skills/notakeynote/scripts/md2deck.py slides.md out/ --style clean
```
Pass `--dark` for dark slides, or `--style dot-matrix | year-in-review | survey`.

---

## Smart Photo Pipeline
Give it a folder of photos. It shrinks each photo, writes numbered contact sheets, and matches photos to slides by file name first, then by topic, showing you a contact sheet before building.

![Photo layouts](docs/photo-layouts.png)
![Photo layouts in each style](docs/photo-layouts-by-style.png)

---

## Requirements & Tests
Python 3 with `playwright`, `Pillow`, `numpy`, `fonttools`, and `brotli`, plus Chrome, Chromium, or Edge (auto-detected on Windows, macOS, and Linux). `opencv-python-headless` is optional for face-aware cropping.

Run the full self-test suite (43 automated checks across engine, editing, undo, slideshow, presenter/audience sync, pen/cam, activities, Hindi/Telugu fonts, Markdown conversion, photo layouts, and email safety):
```bash
python3 -I skills/notakeynote/scripts/selftest.py
```

## Known limits
- Tested in Chrome on Windows and Linux. Firefox, Safari, and real dual-monitor projector hardware are less tested — do a 5-minute test on the presentation laptop before going live.
- Some company email filters quarantine `.html` attachments; use the included backup PDF or a share link (Drive, OneDrive, WeTransfer) as fallback.
- Face-aware cropping needs `opencv-python-headless` and a cascade model file; without it, photos crop around the centre unless you set a focus point.

## Licence & Trademark Notice
MIT Licence — see [`LICENSE`](LICENSE). Bundled fonts are under the SIL Open Font License — see [`THIRD_PARTY.md`](THIRD_PARTY.md).  
*Keynote is a trademark of Apple Inc.; PowerPoint is a trademark of Microsoft Corporation. `notakeynote` is an independent open-source project with no affiliation with Apple or Microsoft.*
