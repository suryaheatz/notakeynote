# Starting looks

`styles/<name>/` holds `theme.css`, one font (`.woff2`, SIL Open Font License, licence text included) and a short README. Copy the folder's files into the project, build the sample deck in `examples/sample-deck/` once to see it, then change colours, type sizes and layout for the client. These are starting points, not locked designs.

| Folder | Feel | Mode | Font |
|---|---|---|---|
| `clean` | Quiet, bright, one blue accent, lots of empty space | Light | Inter |
| `dot-matrix` | Black with a faint dot grid, uppercase dot-style type | Dark | Doto |
| `year-in-review` | Loud colour fields, rounded, heavy type | Bright colour | Figtree |
| `survey` | Friendly, soft grey, one green accent, rounded cards | Light | Nunito Sans |

They are original designs that borrow only a general mood. Do not add anyone's brand names, logos, product imagery or proprietary fonts to a deck or to these files.

If the user's language needs letters the font lacks (Hindi, Telugu, Arabic and others), `build.py` warns. Add a font that has them (for example Noto Sans for that script) as a second family in `--slide-font`.
