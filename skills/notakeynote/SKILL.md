---
name: notakeynote
description: Build a self-contained offline HTML presentation with a PowerPoint-style interface (slide thumbnails, speaker notes, presenter view, slideshow, live pen & laser, webcam PiP) and built-in activities (flashcards, myth or fact, sorting, ranking, timers). Use for workshops, training sessions, creator/YouTube talks, or any presentation that must run offline, be presented with a presenter view, or be interactive, or when the user names this skill. Not for edits to an existing .pptx or Google Slides file, or when a .pptx is asked for.
---

# notakeynote: interactive presentations

Produces decks as self-contained HTML files with a PowerPoint-style interface: slide thumbnails, speaker notes, slide sorter, F5 slideshow, presenter view on a second screen, in-place text editing, click activities. Works offline with fonts and images inside the file.

The engine (interface and behaviour) is fixed and bundled. The slide design is new for every project. Four starting looks are in `styles/` (see `references/styles.md`).

## 0. Choose a mode
Ask once, up front, unless the user already said. If the user asks for a fast/instant deck (e.g., from a topic, blog post, or Markdown with no client handoff), use **Instant**. Otherwise default to **Guided**. Remember the choice for the rest of the conversation.

| | Instant | Quick | Guided (default) | Client |
|---|---|---|---|---|
| For | Fast creator/personal deck in one shot | A deck for the user's own use | A deck the user will present | A deck handed to someone else to present |
| Questions | None if topic/source is clear (pick style & light/dark) | The three required ones | Full brief (section 1) | Full brief |
| Approval stops | None — build & test directly | Outline only | Outline, template slides, photo pairing (if photos), pilot section | Same as Guided |
| Offline test | Yes | Yes | Yes | Yes |
| Launchers, backup PDF, How to present.pdf | No | No | Offer | Yes |
| Online version | No | No | Offer | Yes |
| Paste-able message to the client | No | No | No | Yes |
| KT.md log | No | If source files are handed over | If source files are handed over | Yes |

**In Quick, Guided, and Client modes:** ask who the audience is, how long the session is, and how far the content may deviate from the source. Always run `selftest.py` and the offline `test.py`, and say honestly what was not tested.

## 1. Brief
Read any source material first, then ask only what it doesn't already answer:
1. Who is the deck for (client) and who will present it?
2. **Audience**, and how much do they already know?
3. **Duration**, and is it split across days or sessions? (Decides slide count and whether to make one file per session.)
4. **Deviation**: how far may the content leave the source? Offer: none, light rewording for slides, or free to add examples and research.
5. Light mode, dark mode, or a mix of both? For a mix, suggest where each goes (dark for section openers, timers and closers; light for reading-heavy slides). If unsure: light for bright rooms and projectors, dark for dim rooms or large LED screens.
6. A starting look: run `python3 -I ../../taste/recommend.py` with the user's brief answers (`--deck-type`, `--density`, `--whitespace`, `--bg-mode`) and offer the top matching style groups from `../../taste/groups.json` (plus the 4 classic looks in `styles/`). **Font lock rule:** layouts can be adopted across groups and colors can be adapted to user wishes, **but never swap a style's locked font family** (`../../taste/fonts.json`). Never reuse a previous client's look by default.
7. Per project: presenter intro slide with photo, pre-filled speaker notes, brand assets, folder of photos.

## 2. Content & design rules
- **First-principles order:** Establish the foundational concept/context *before* testing the audience with a Myth/Fact, quiz, or complex metrics.
- **Single point of focus per slide:** Use the built-in archetypes in `assets/layouts.css` (`ly-stat-rows`, `ly-stat-hero`, `ly-2col`, `ly-quote`, `.k`, `.src`) instead of inventing ad-hoc CSS grids. Every slide must have **one** clear visual hero (one claim, one hero number, or one visual). Never put 3 equal-weight giant KPIs + a multi-line caveat paragraph on the same slide — everything fights for attention. Keep flashcard backs (`.fa.bk`) concise (≤ 18 words) so they never clip.
- **Caveats go in Speaker Notes:** Keep slides scannable. Put methodology disclaimers, caveats, and long explanations in `<aside class="notes">...</aside>`, not as a 3-line paragraph on the slide (keep only a short 1-line source citation if needed).
- **Balanced 1920×1080 canvas:** Use centered layout (`.s.c`) or a 2-column split for single-quote / Myth-or-Fact slides so half the slide is never dead empty.
- **Taste registry & anti-patterns:** Before authoring slides, read `../../taste/anti-patterns.md` (hard red lines) and `../../taste/library.json` (match `tone_tags` and `compiled` `ly-*` archetypes to the user's vibe; never repeat the same layout on two consecutive slides).
- Stick to the source material within the deviation level agreed. Never invent facts, numbers or quotes.
- Flag conflicts inside the source and any figure that could not be verified, in the reply, not on the slides.
- Write for the named audience and fit the stated duration, including time for activities and Q&A.

## 3. Approval stops
Stop and wait for a yes at each stop that the mode includes:
1. **Slide outline**: slide-by-slide plan with timings, where each activity goes, and (if photos) which slides will have one.
2. **Template slides**: the look for this client, shown as samples before any full content: title, headline + subtitle, bullets, image variations, one activity, and how overflowing text is handled. Show them in the chosen mode (for a mix, show both) and check text contrast in each. State fonts, padding and spacing.
3. **Photo pairing** (only with photos): see `references/photos.md`. Prepare the photos, describe them, match them to slides, build, and show the contact sheet. Wait for a yes.
4. **Pilot section**: build one session or section completely, hand it over to try. Build the rest only after approval.

## 4. Build
Read `references/authoring.md` for the file format and activity markup, and `references/photos.md` when there are photos. Then, from this skill's folder:
```bash
python3 -I scripts/selftest.py                   # first, every time: engine checks, all must pass
python3 -I scripts/photos.py prepare <raw photos> <project>   # only with photos
python3 -I scripts/build.py <project> <out>      # self-contained .html per file
python3 -I scripts/md2deck.py <slides.md> <out> --style clean # optional: build directly from Markdown
python3 -I scripts/test.py "<out>/<name>.html"   # offline run of editor, show, presenter view, activities
python3 -I scripts/contact.py "<out>/<name>.html" <png> [--photos-only]   # one picture of all slides
python3 -I scripts/handoff.py <out>              # optional launchers (as .bat.txt), backup PDFs, How to present.pdf
python3 -I scripts/package.py <out> "<Name>"      # mail check, zip, cover note for the client
```
Needs Python `playwright`, `Pillow`, `numpy`, `fonttools` + `brotli` (font coverage check), Chrome/Chromium/Edge (auto-detected on Windows, macOS, and Linux, or pass path as the last argument), and optionally `opencv-python` (face-aware crops). Install what is missing with `pip install --break-system-packages`.

Run `test.py` on every output file and fix every FAIL. Fix or raise every WARNING that `build.py` prints (a font without Hindi or Telugu letters, a photo without alt text, a soft low-resolution photo). Look at rendered slides before sending; passing tests does not mean they look right. Do not rewrite the engine for a normal deck.

Include activities where they help the audience: flashcards, myth or fact, sorting, ranking, timers, step-by-step bullets. Vary them and place them to break up long stretches.

## 5. Deliver
- **All modes:** the built .html file(s), plus the honest list of what was not tested.
- **Guided and Client:** run `package.py`. It refuses any file type mail systems block (.bat, .exe, .js, .ps1 and similar), zips the .html file(s), `PDF backup/`, `How to present.pdf` and a ready `Message to client.txt`, and says which mail limits the size fits. Never put an executable in the package: the .html file is the launcher, and F5 gives a full screen with no tabs. Always offer a share link (WeTransfer, Drive, OneDrive) as the safest route, and tell the user the PDF is the fallback if a company filter blocks .html.
- **Client:** an online version (publish the built deck as a private artifact, give the link, check it opens; saving from inside the online page is not guaranteed, the offline file is the master) and a short message the user can paste to the client, including a request for a 5-minute test on the real laptop and projector.
- Typically untested: Windows/Edge, the optional launcher, a real second screen or projector, Ctrl+S overwrite. Say which apply.

Keep a `KT.md` log of changes and decisions during the build and include it whenever source files are handed over (not in the client zip).
