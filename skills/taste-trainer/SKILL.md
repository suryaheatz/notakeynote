---
name: taste-trainer
description: Extract structural layout archetypes and aesthetic vibe tokens from inspiration images (or Accept/Reject feedback) into taste/library.json and taste/anti-patterns.md, without copying brand names, logos, or copyrighted assets. Use when the user uploads design inspiration, asks to train or expand notakeynote's layout taste, or rejects a slide design.
---

# taste-trainer: Train `notakeynote` Layout & Vibe Taste

Converts visual inspiration into **reusable geometry** (`layouts.css` + `taste/library.json`) and **tokenized vibes** (`theme.css`), while logging design red lines to `taste/anti-patterns.md`.

## 1. On an Accepted Image (Extract, Never Copy)
When the user uploads an inspiration image or marks a layout as **Accepted**:
1. **Strip all brand identity:** Ignore company names, logos, photos, and sample copy.
2. **Classify the Vibe** (add/update in `taste/library.json` under `vibes`):
   - `palette_mode`: `duotone-plus-accent` | `monochrome-high-contrast` | `muted-editorial` | `vivid-color-field` | `dark-neon`
   - `edge_character`: `swiss-sharp` | `soft-rounded` | `tight-bento-round` | `neo-brutalist`
   - `typography_voice`: `tight-grotesk` | `editorial-serif-mix` | `mono-tech` | `friendly-rounded`
   - `surface_rhythm`: `flat-matte` | `subtle-tint` | `alternating-accent-dark-light` | `dot-or-grid-pattern`
   - `density`: `airy` | `balanced` | `tight-bento`
   - `tone_tags`: descriptive tags (e.g., `["edgy", "non-conventional", "modern-agency"]`)
3. **Extract 1–4 Structural Layouts** (add under `layouts` in `taste/library.json`):
   - Give each a unique `ly-*` `archetype_id`, `composition`, `density`, `hierarchy_anchor`, `when_to_use`, and strict `slots` + word budgets.

## 2. On a Rejected Slide or Layout
When the user rejects a slide or explains why something looks bad:
- Append a concise rule to `taste/anti-patterns.md` naming what failed and what to do instead.

## 3. Compiling Queued Layouts into `notakeynote`
When compiling a `"status": "queued"` layout into `skills/notakeynote/assets/layouts.css`:
1. Use **only CSS Grid/Flexbox + CSS custom properties** (`--accent`, `--muted`, `--surface`, `--border`, `--radius`, `--slide-bg`, `--slide-ink`). Zero hardcoded hex colors or external URLs.
2. Document the HTML markup and word budgets in `skills/notakeynote/references/authoring.md`.
3. Add a stress test to `skills/notakeynote/scripts/selftest.py` (testing min/max word budgets, `test.py` inner-box clipping, and all 4 starter styles).
4. Mark `"status": "compiled"` in `taste/library.json`.
