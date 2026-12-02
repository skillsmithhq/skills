---
name: kdp-print-preflight
description: "Check an Amazon KDP print book (paperback or hardcover) before upload: interior page size and bleed, page count, embedded fonts, text inside the outside and gutter margins, image resolution, cover size and spine, spine text near the folds, text on hardcover hinges, and a clear barcode area. Ships a local script (PyMuPDF only) and reports pass, warn or fail per check. Use before uploading a KDP interior or cover PDF, or after any rebuild of one."
---

# kdp-print-preflight

KDP rejects files late in the upload flow, or prints them with problems it doesn't flag: cut-off text, blurry images, a title sliding off the spine. This skill checks the PDFs locally first, with `scripts/kdp_preflight.py`.

## Instructions

1. **Collect the book settings.** Ask for any you can't find in the project's notes or build script: format (paperback or hardcover), trim size, bleed or no bleed, paper (white, cream, standard colour or premium colour), and the paths of the interior and cover PDFs.
2. **Check the setup.** The script needs Python 3.9+ and PyMuPDF. If `python3 -c "import pymupdf"` fails, ask before running `pip install pymupdf`, ideally inside the project's virtual environment.
3. **Run it:**
   `python3 scripts/kdp_preflight.py --format paperback --trim 8.5x11 --bleed --paper white --interior interior.pdf --cover cover.pdf`
   - For a **hardcover**, KDP doesn't publish its case-wrap formula, so the built-in size is only an estimate. Ask the user to download KDP's cover template for the trim, page count and paper, then rerun with `--cover-size WIDTHxHEIGHT` from that template.
   - Add `--expect-fonts N` when the book is meant to use N distinct fonts. Two font files that share an internal PostScript name get merged into one in the PDF, so a "SemiBold" can silently print as "Black".
   - Add `--json` for machine-readable output.
4. **Look at the pages, too.** The script checks geometry, not design. Render the cover and a few interior pages to PNG and look at them. Check text that is technically inside the margin but crowds a frame, and elements centred on the page instead of on the frame.
5. **Report** a table with one row per check: status, detail and the fix. Then give the remaining manual steps:
   - Compare the cover size with KDP's template.
   - Order a printed proof, especially for colour books.
   - Re-read the KDP content and AI-disclosure questions.

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/kdp-print-preflight.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\kdp-print-preflight.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled scripts, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future books: the user corrected the result, KDP rejected or flagged something this skill missed, or a printed proof showed a problem. Write one dated line with what happened and what to check next time, for example: `2026-12-05: KDP flagged front-cover text 0.1 in from the spine fold; check front and back text against the folds, not only spine text.`
- Don't save facts about one book (title, page count, file paths), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `interior`: interior PDF path.
- `cover` (optional): full-wrap cover PDF path.
- `format`, `trim`, `bleed`, `paper`: the settings that will be chosen in KDP.
- `cover_size` (hardcover): full cover width x height from KDP's template.

## Outputs

A pass/warn/fail table, with page numbers and the offending text for each problem. Fail means KDP will reject the file or print it wrongly. Warn means it may print badly or needs a manual check. The script exits with 1 if anything failed.

## Constraints

- Treat the script's figures as KDP's published rules as of late 2026, not as current fact. Each figure is written in the script header. Tell the user to confirm anything that decides pass or fail on kdp.amazon.com, because KDP changes them.
- Never call a hardcover cover correct on the estimated formula alone. It must match KDP's template.
- Don't edit the user's build files or PDFs. Report the fixes; apply them only when asked.
- A pass doesn't replace a printed proof. Say so.

## Examples

### Example 1

Input: "check my 8.25 x 11 hardcover, 84 pages, premium colour, before I upload"

Output:
- Every interior check passes: 84 pages, 8.375 x 11.25 in with bleed, fonts embedded, text at least 0.375 in inside the trim, lowest image 300 DPI.
- The cover is 18.462 x 12.418 in on the estimated formula. The spine text clears both folds, the hinges are clear, and the barcode area is plain.
- Warning: the hardcover size is unconfirmed. Download KDP's template and rerun with `--cover-size`.
- Warning: 4 distinct fonts were found where 5 were expected. Two Fraunces weights share one internal name. Rename them with fontTools (name IDs 1, 4 and 6), then rebuild.

### Example 2

Input: a 32-page 6 x 9 paperback where the cover has the title on the spine

Output: FAIL, "Cover text placement". KDP allows spine text only on books with more than 79 pages, and this book has 32. Remove the spine title, or keep the spine a plain colour.
