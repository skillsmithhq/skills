---
name: kdp-cover-wrap
description: "Work out the full-wrap cover for an Amazon KDP paperback or hardcover: total width and height, spine width from page count and paper, bleed or wrap, hinge, safe zones and barcode box. Then build or check a cover so nothing important sits on a fold, a hinge or the barcode area. Writes a guide overlay PNG for visual checking. Use when designing a KDP cover, when the page count changes, or when a cover is rejected for size or spine problems."
---

# kdp-cover-wrap

A KDP cover is one PDF: back, spine and front side by side, with bleed (paperback) or a wrap (hardcover) around the outside. Its size depends on the trim, the page count and the paper, so it changes whenever the interior does. `scripts/cover_dims.py` computes the zones and can draw them over an existing cover.

## Instructions

1. **Get the inputs:** format, trim size, final page count (from the built interior PDF, not a plan), and paper (white, cream, standard colour or premium colour).
2. **Compute the layout:** `python3 scripts/cover_dims.py --format paperback --trim 8.5x11 --pages 106 --paper white`. It prints:
   - the total size and spine width;
   - the x position of each fold;
   - the safe area of the front and back;
   - the barcode box.

   For a **hardcover**, the formula is a third-party estimate: a 15 mm wrap, boards 5 mm wider than the trim, and a 10 mm hinge. Tell the user to download KDP's hardcover template, and pass its total size with `--cover-size` so the zones come from it.
3. **Place elements against the zones**, not by eye:
   - Front: centre the content on the front panel, minus any hinge, not on the whole sheet.
   - Spine: centre the text on the spine. Keep it at least 0.0625 in from each fold. For paperbacks, add spine text only when the book has more than 79 pages.
   - Back: keep the barcode box plain. KDP prints a white barcode box there and covers whatever is under it.
   - Hardcover: keep text out of the wrap and off both hinges.
   - Frames and borders: keep them well inside the safe line. Trimming and wrapping drift by about 1/8 in, and a thin frame near an edge shows that drift.
   - Match the KDP metadata exactly: the title on the cover must match the title field, with no extra words such as "The".
4. **Check the built cover:** `python3 scripts/cover_dims.py ... --overlay cover.pdf --out guides.png`. This draws the folds, hinges, safe lines and barcode box over a render of the cover. Look at it, and also run `kdp-print-preflight` if it's installed.
5. **When the page count changes**, recompute and rebuild the cover. The spine width and total width change with every page.

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/kdp-cover-wrap.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\kdp-cover-wrap.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled scripts, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future books: the user corrected the result, KDP rejected or flagged something this skill missed, or a printed proof showed a problem. Write one dated line with what happened and what to check next time, for example: `2026-12-05: user's layout tool exports covers at 72 DPI by default; ask about export settings before overlaying.`
- Don't save facts about one book (title, page count, file paths), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `format`, `trim`, `pages`, `paper`.
- `cover_size` (hardcover, recommended): total size from KDP's template.
- `cover` (optional): an existing cover PDF to overlay.

## Outputs

A dimension table: total size, spine width, fold positions, safe areas, and the barcode box. Optionally, a guide overlay PNG plus a list of elements that cross a zone.

## Constraints

- Paper thickness and bleed figures come from KDP's help pages as of late 2026, and are listed in the script. Tell the user to confirm them. Never present the hardcover estimate as KDP's official size.
- Don't print a price, a website link, a "Volume 1" or a promise of future books on the cover unless it's true when the book goes live. KDP's rules and buyer trust both depend on it.
- Don't print a title, subtitle or author on the cover that differs from the KDP metadata.

## Examples

### Example 1

Input: "8.5 x 11 paperback, 106 pages, white paper, with bleed: what size is the cover?"

Output: 17.489 x 11.25 in. The spine is 0.239 in, so spine text is allowed (more than 79 pages) but must be small: about 7–8 pt, centred, then confirmed with the preflight. The back panel runs 0.125 to 8.625 in, the spine 8.625 to 8.864 in, and the front 8.864 to 17.364 in. The barcode box is 2 x 1.2 in, bottom right of the back panel.

### Example 2

Input: an overlay of a hardcover cover where the back-cover text column looks off-centre

Output: the heading is centred on the board width, but the cream panel behind it is inset 0.45 in on the left and 0.15 in from the hinge on the right. Centre both the heading and the text column on the panel's own centre, with equal insets.
