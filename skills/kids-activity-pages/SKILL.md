---
name: kids-activity-pages
description: "Generate original activity pages for children's print books in code (mazes, letter tracing, finger paths, dot-to-dot, size comparisons, cut-and-paste) with rules that make them usable by small children and printable by KDP: open maze entrances and exits, visible start markers, few pen lifts, numbers that don't collide, thick lines, and page layouts centred on the frame. Use when building or fixing activity pages for an activity book, workbook or picture book."
---

# kids-activity-pages

## Instructions

1. **Detect the project's tooling.** Use whatever already builds the book: ReportLab, PyMuPDF, Cairo, SVG, InDesign scripts or LaTeX. Reuse its page size, frame, fonts and colours. Add procedural generators to it; don't start a new pipeline.
2. **Keep the content original.** Generate mazes, paths and dot layouts procedurally. Draw outlines from the project's own art, or from art under a licence that allows commercial print use, and record the licence. Never trace or copy pages from existing books.
3. **Apply the rule for each activity type:**
   - **Mazes:**
     - Generate a perfect maze (a recursive backtracker on a grid), sized to the age: about 5x5 to 7x7 cells for ages 3–5.
     - Open the entrance and exit through the outer wall, and extend the lane past the wall. Use flat line caps there so the opening reads as open.
     - Put a clear start marker and a goal picture at the two ends.
     - Make lanes at least 0.35 in wide for finger mazes.
   - **Letter and finger tracing:**
     - Use the same stroke order as the series. Wide lanes with a dotted centre line, a numbered start dot per stroke, and an arrow beside each stroke.
     - When two strokes start at the same point (A, B, E, M and others), move the later dot along its own stroke until it is about 18 pt from every dot already placed. Otherwise it hides the first dot.
     - Use one caption size for all letters on a page.
   - **Paths:** waves, zigzags, loops and steps. Real loops need a radius larger than the lane width, or they collapse into cusps. Put the direction arrows beside the lane, never on it.
   - **Dot-to-dot:**
     - Order the dots so the drawing is one continuous line where possible. Use an Euler path over the outline graph, and add a new numbered start only for a genuinely separate part.
     - Space the dots evenly along the arc length.
     - Place each number where it doesn't collide with another number, a dot or a line, and drop any number that has no room rather than overlap it.
     - Keep the counts age-appropriate: 1–10 for age 3, up to 20–30 for ages 5–6.
   - **Size comparison:**
     - Scale the reference figure (for example, a child about 1.1 m tall) and the subject to the same metres-per-point scale.
     - Chunky cartoon art makes small animals look too tall, so scale them by a realistic height instead.
     - Cap the reference figure at about 60% of the area height.
     - Remove props such as rocks and nests from silhouettes, and fill holes.
     - Write short labels ("about 75 cm long"), placed so they never overlap.
   - **Cut-and-paste:** solid cut lines at least 1 pt for ages 3–4, dashed lines for older children. Put pieces on single-sided pages (a blank back) so cutting doesn't destroy another activity.
4. **Lay out the page:**
   - Centre each grid on the frame of that page, not on the trim. Pages with a gutter have frames offset by side.
   - Centre the last, shorter row.
   - Spread spare space evenly instead of leaving the bottom third empty.
5. **Verify by rendering.** Render every generated page and look at it. Check that every maze is solvable and its exits are open, that every start dot is visible, and that no text overlaps. Then run the project's preflight (for KDP, `kdp-print-preflight`).

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/kids-activity-pages.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\kids-activity-pages.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled scripts, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future books: the user corrected the result, KDP rejected or flagged something this skill missed, or a printed proof showed a problem. Write one dated line with what happened and what to check next time, for example: `2026-12-05: user said 4-year-olds couldn't follow 0.35 in maze lanes on the proof; offer 0.45 in for ages 3-4.`
- Don't save facts about one book (title, page count, file paths), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `activity`: the type, and the age range.
- `book`: the build script or layout tool, page size, and style.
- `art` (optional): the outlines or characters to use.

## Outputs

Generator code added to the project's build, and rendered pages. For each page, a short note says what was checked (solvable, exits open, no collisions).

## Constraints

- Only original or properly licensed content. Never reproduce pages, characters or puzzles from other books.
- Don't claim educational outcomes ("improves handwriting by …") without a source. Plain descriptions such as "builds hand control" are fine.
- Keep every line, lane and number big enough for the stated age, and keep text inside the print safe area.

## Examples

### Example 1

Input: "on the finger maze page, keep the ends open"

Output:
- The maze's entrance lane now runs out through the top wall to a start dot under the baby dinosaur, and the exit runs out through the bottom wall into the nest.
- The lane ends use flat caps so both openings read as open.
- The page was re-rendered, and the solution path from start to nest was checked.

### Example 2

Input: "tracing page: the stroke 1 dots are missing on A, B, E, F"

Output: stroke 2 started at the same point and its dot covered stroke 1's. Later dots now slide along their own strokes until they are about 18 pt clear of earlier dots. All 26 letters were re-rendered, and every numbered dot is visible.
