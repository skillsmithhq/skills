---
name: print-book-qa-review
description: "Run a read-only quality review of a print book before publishing: one reviewer for every interior page and a separate one for the cover. They render every page, look for overlaps, cramped or off-centre layout, hidden elements, facts that disagree between pages, misleading promises and KDP placement rules, and report must-fix, should-fix and nice-to-have items with page numbers and concrete fixes. Use when a book PDF is about to be uploaded, or after a large round of layout changes."
---

# print-book-qa-review

Automated preflight checks catch geometry. They miss what a buyer notices: two labels printed on top of each other, a tracing start dot hidden under another dot, a "coming soon" line that will be false after launch, a fact that says 11 m on one page and 12 m on another. This skill finds those by having reviewers look at every rendered page.

## Instructions

1. **Freeze the files.** Note the paths of the interior and cover PDFs and their build script. Don't rebuild them during the review, so every reviewer sees the same file.
2. **Run two independent reviews**, in parallel if the agent supports sub-agents. If it doesn't, run them one after the other in separate passes. Both are read-only: they report and never edit. They write their renders to a scratch folder.
   - **Interior reviewer**, every page:
     1. Render each spread at about 60 DPI, plus 130–150 DPI crops wherever something looks tight.
     2. Extract the text and run a check for overlapping glyphs and text spans.
     3. Measure the distance from each text block to the trim.
     4. Compare every repeated fact across pages: sizes, dates, places, counts, page references in the contents and answers.
   - **Cover reviewer**:
     1. Draw an overlay of the wrap, folds, hinges and barcode box (`kdp-cover-wrap` can do this).
     2. Check centring against the actual panel or frame.
     3. Check that the title matches the metadata.
     4. Check spine text, QR codes (decode them) and the wording of every claim.
3. **Checklist for both reviewers:**
   - **Collisions:** labels on top of other labels or art, captions auto-shrunk smaller than their siblings, numbered markers drawn over each other.
   - **Centring:** content centred on the trim when it should be centred on the frame (odd and even pages have different frames when there is a gutter), last rows of a grid left-aligned instead of centred, and uneven margins inside cards and panels.
   - **Empty space:** pages with a third or more empty at the bottom, and blocks floating high on the page.
   - **Art:** white or wrong-coloured patches, props such as rocks and nests counted as part of a silhouette, holes in silhouettes, art clipped by a frame, and low resolution.
   - **Typography:** one weight secretly printing as another (fonts sharing an internal name), straight and curly quotes mixed, and lines that leave one word alone.
   - **Honesty:** promises of future volumes, "coming next", "until the next adventure", other books named that aren't published yet, claims (free, exclusive, award) the seller can't back, and a copyright or author line that differs from the metadata.
   - **Facts:** the same figure on every page where it appears, cautious wording for estimates, and nothing referenced that isn't in the book (for example, a glossary example naming an animal the book doesn't include).
   - **Print rules:** text inside the safe margins, nothing important on folds or hinges, a plain barcode area, and spine text only where allowed.
4. **Each finding** gives:
   - the page or pages;
   - what is wrong;
   - why a buyer would notice it;
   - the code location in the build script, if there is one;
   - a concrete fix with numbers ("cap the scale so the child is at most 60% of the area height", not "make it smaller").
5. **Merge the two reports.** Remove duplicates and anything already being fixed, then rank them: must-fix (blocks upload or misleads), should-fix (visible to buyers), nice-to-have.
6. **After fixing,** rebuild, run the preflight, and look again at every page that changed. Fixes often move other elements. Delete any function you replace only after checking that nothing between it and the next function was removed with it.

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/print-book-qa-review.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\print-book-qa-review.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled scripts, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future books: the user corrected the result, KDP rejected or flagged something this skill missed, or a printed proof showed a problem. Write one dated line with what happened and what to check next time, for example: `2026-12-05: the proof showed dark art printing muddy on cream paper; check large dark areas on cream and standard colour.`
- Don't save facts about one book (title, page count, file paths), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `interior`: interior PDF, and the build script if there is one.
- `cover`: cover PDF.
- `metadata` (optional): the title, subtitle, author and listing text, to check that they match.

## Outputs

One merged findings list (must-fix, should-fix, nice-to-have), with pages and fixes. It also lists the pages checked and found fine, and the folder holding the renders.

## Constraints

- Reviewers never edit the project. Only the main session applies fixes, after the review.
- Never mark a page fine without rendering it. The extracted text alone hides overlaps and clipping.
- Report misleading wording as must-fix even if the layout is perfect.
- Don't invent facts while fixing them. Mark uncertain figures to be checked against a source.

## Examples

### Example 1

Input: an 84-page children's hardcover about to be uploaded

Output (excerpt):
- **Must-fix, pages 29, 55:** the size-check label "Juravenator, the only fossil, a young animal, is about 75 cm" overlaps "a 5-year-old". Use a short label ("about 75 cm long") and place it at least 12 pt right of the child label.
- **Must-fix, page 80:** the series page lists two books that aren't published yet. Publish them first or remove them from the page.
- **Should-fix, page 3:** the bookplate box is centred on the trim, not the frame, and sits 4 pt off. Use the frame centre.
