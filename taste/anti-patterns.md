# Design Anti-Patterns (Never Do These)

Recorded from real deck reviews and rejected layouts. Every item here is a hard red line for `notakeynote`.

1. **No competing hero KPIs + caveat wall:** Never put 3 equal-weight giant numbers with identical accent bars AND a 3-line caveat paragraph on the same slide. Keep 1 hero (or max 2–3 rows in `ly-stat-rows`) and move caveats to `<aside class="notes">`.
2. **No cramped or clipped flashcards:** Never put > 18 words on `.fa.bk`. If `scrollHeight > clientHeight`, shorten the copy or split into two cards.
3. **No unframed left-stacked Myth/Fact:** Never leave `.myth` buttons + `.rv` + `.ans` stacked on the left with 50% dead whitespace on the right. Center with `.s.c` or pair in a balanced 2-column layout.
4. **No quiz before basics:** Establish first-principles context before testing the audience with Myth/Fact, flashcards, or dense metrics.
5. **No consecutive layout repeats:** Never use the exact same `ly-*` archetype on two back-to-back slides.
6. **No unframed 3-column text/KPIs floating on white:** Avoid 3 plain numbers (`30%`, `4x`, `100%`) or 3 plain bullets with tiny labels sitting on raw white. Use `ly-kpi-bento` (rounded surface cards) or `ly-stat-rows` (paired horizontal rows) instead.
7. **No sparse 4-quadrant text-only grids:** Never put 2–3 words in each quadrant of a huge empty 2×2 grid (`Security`, `Integrations`, `Customization`, `Scalability`). Use `.card` with concise body copy or `ly-pillars-4-num`.
8. **No generic soft-corporate clichés:** Avoid dated pastel waves, concentric ring backgrounds, or unstyled neon bar charts on black.
