# Starting looks

`styles/<name>/` holds `theme.css`, one font (`.woff2`, SIL Open Font License, licence text included) and a short README. Copy the folder's files into the project, build the sample deck in `examples/sample-deck/` once to see it, then change colours, type sizes and layout for the client. These are starting points, not locked designs.

| Folder | Feel | Mode | Locked Font |
|---|---|---|---|
| `clean` | Quiet, bright, one blue accent, lots of empty space | Light | Inter |
| `dot-matrix` | Black with a faint dot grid, uppercase dot-style type | Dark | Doto |
| `year-in-review` | Loud colour fields, rounded, heavy type | Bright colour | Figtree |
| `survey` | Friendly, soft grey, one green accent, rounded cards | Light | Nunito Sans |
| `editorial-volt` | Acid volt (`#D8FF00`), obsidian & warm stone, photo-in-card bento | Light / Volt | Space Grotesk |
| `swiss-vermilion` | Warm paper & charcoal, bold vermilion accents, strict Swiss grid | Light / Dark | DM Sans |
| `cobalt-bento` | Crisp white & deep navy, cobalt blue SaaS bento cards | Light / Dark | Plus Jakarta Sans |
| `forest-editorial` | Deep pine & soft sage, calm executive hierarchy | Light / Dark | Figtree |
| `mono-swiss` | Strict monochrome black/white/stone, 1px rules, giant numerals | Light / Dark | Inter |

**Font-Lock Rule:** Layouts (`assets/layouts.css`) can be adopted across styles and colors can be adapted to user wishes, **but never swap a style's locked font family**.

They are original designs that borrow only a general mood. Do not add anyone's brand names, logos, product imagery or proprietary fonts to a deck or to these files.

If the user's language needs letters the font lacks (Hindi, Telugu, Arabic and others), `build.py` warns. Add a font that has them (for example Noto Sans for that script) as a second family in `--slide-font`.
