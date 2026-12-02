---
name: kdp-listing
description: "Write and check the Amazon listing for a KDP book: title and subtitle, description with KDP's supported HTML, 7 keywords, up to 3 categories, and reading age, all drawn from the actual book and checked against KDP's metadata rules (no rank or promotion claims, reviews, links, prices, time-sensitive or unprovable claims). Ships a local checker script and gives paste-ready fields with character counts. Use when a KDP book is ready to publish, when a listing isn't selling or was flagged, or when a new edition changes the content."
---

# kdp-listing

The listing is what a buyer sees before the book: title, subtitle, description, and the keywords and categories that decide where it shows up. KDP removes or blocks listings that break its metadata rules, and a listing that over-promises earns returns and bad reviews. This skill writes the listing from the book itself, then checks it with `scripts/listing_check.py`.

## Instructions

1. **Read the book first.** Open the interior PDF or manuscript and the cover. Record what is actually inside: the page count, the number and types of activities or chapters, the age range it was designed for, and anything special (single-sided pages, large print, answer key). Every claim in the listing must trace to this. If there is no file, ask for one; don't write a listing from a title alone.
2. **Collect the settings:** format (paperback, hardcover, eBook), primary marketplace, the author or pen name exactly as on the cover, any series name, the seller's other books, and who buys it (a parent for their own child, a gift buyer, a teacher).
3. **Check the current rules.** Fetch and date KDP's help pages: *Metadata Guidelines for Books*, *Write a Book Description*, *Make Your Book More Discoverable with Keywords*, *KDP Categories*, and, for children's books, the reading-age guidance. The script's figures are from 2026-12-02 and listed in its header. If a page says something different, the page wins; tell the user.
4. **Write each field:**
   - **Title:** exactly the title printed on the cover. Nothing added.
   - **Subtitle:** what the book is and who it's for, in words a buyer would type ("A Cutting Practice Activity Book for Kids Ages 3–5"). Title and subtitle together must be under 200 characters. No "bestselling", "free", "#1", trademarks, other authors, or repeated filler words like "book" or "journal".
   - **Description:** open with one sentence that says what the child or reader gets. Keep the first paragraph to about 150 words. Add a short bullet list of what's inside, with real counts from step 1. Use only KDP's supported tags (`b`, `i`, `em`, `u`, `p`, `br`, `ul`, `ol`, `li`, `h1`–`h6`), and stay under 4000 characters including tags. For children's books, add a safety note where it applies (for example, adult supervision with scissors).
   - **Keywords (7):** phrases of 2–3 words that a buyer would type, covering different angles: the activity, the age, the occasion (a gift, a birthday), the theme, and the skill practised. Prefer phrases that aren't already in the title or subtitle. Each must describe this book; no other authors, brands or unrelated popular terms.
   - **Categories (up to 3):** where a buyer browsing would expect to find this book. Before suggesting one, check that books like it are already listed there.
   - **Reading age and audience:** match what the book was designed for, not a wider range chosen to reach more buyers.
5. **Run the checker.** Save the fields as JSON (keys: `title`, `subtitle`, `author`, `cover_title`, `description`, `keywords`, `categories`) in a scratch folder and run `python3 scripts/listing_check.py listing.json`. It needs only Python 3.9+. Fix every fail. For each warn, fix it or state why it's fine.
6. **Do the checks the script can't:**
   - Trademarks and brand names, including character names, toy brands and branded teaching methods.
   - Names of other authors or books.
   - The truth of every claim. Compare each one with what you found in step 1.
   - Whether the title matches the cover, if the user didn't give `cover_title`.
   - On amazon.com, type each keyword and check that the search suggestions and results fit this book. If you can't search, list this as a step for the user.
7. **Report:**
   - Each field, ready to paste, with its character count.
   - The checker's table.
   - Which keywords and categories you chose and why.
   - The manual checks, with their results or as steps for the user.
   - The rules you used, with the date each was checked.

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/kdp-listing.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\kdp-listing.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled script, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future listings: the user corrected the result, or KDP flagged or blocked a listing for something this skill missed. Write one dated line with what happened and what to check next time, for example: `2026-12-05: KDP blocked a subtitle that named a branded teaching method; check method names as trademarks.`
- Don't save facts about one book (title, keywords, sales), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `book`: the interior PDF or manuscript, and the cover.
- `format`, `marketplace`, `author`, `series` (optional).
- `buyer` (optional): who buys it and for what occasion.
- `current_listing` (optional): an existing listing to review or improve.

## Outputs

Paste-ready title, subtitle, description (HTML), 7 keywords, up to 3 categories and a reading age, each with its character count. Also the checker's pass/warn/fail table, the manual checks, and the dated rules used. The script exits with 1 if anything failed.

## Constraints

- Never invent content, counts, reviews, awards, endorsements or outcomes. If the book doesn't show it, the listing doesn't say it.
- Don't promise future books, volumes or "coming soon" content, and don't mention prices, discounts or availability. KDP doesn't allow it, and it ages badly.
- Don't claim educational results ("teaches reading in 7 days", "improves handwriting") without a source. Plain descriptions such as "practice for small hands" are fine.
- Never use other authors' names, other books' titles, or trademarks in any field, and never stuff keywords into the title or subtitle.
- Never promise sales, rankings or income from a listing change.
- Don't publish or change anything in the user's KDP account. Hand over the text, and let the user paste it.

## Examples

### Example 1

Input: "here's my 44-page dinosaur scissor-skills book PDF and cover: write the KDP listing"

Output (excerpt):
- **Title** (19 characters): Dino Scissor Skills
- **Subtitle** (73): A Cutting Practice Activity Book for Kids Ages 3–5 with 40 Dinosaur Pages
- **Description** (676 characters): an opening line, a 3-sentence paragraph, a 4-item "Inside you'll find" list built from the 40 activity pages counted in the PDF, and a scissors safety note.
- **Keywords:** cutting practice for toddlers · preschool activity book · dinosaur gifts for kids · cut and paste workbook · fine motor skills activities · kindergarten prep workbook · scissor practice for preschoolers
- **Checker:** 0 fail, 0 warn. **Manual:** no trademarks found. The "ages 3–5" claim matches the line thickness the book was designed for. Keyword searches on amazon.com are listed as a step for the user.

### Example 2

Input: an existing listing to review, with the subtitle "Best Gift for Kids! Montessori Activity Book #1 — Volume 1"

Output: the checker fails "#1" (a sales-rank reference). The manual checks add three more:
- "Montessori": check whether it's used as a trademark in the marketplace, and use plain wording ("hands-on practice") if in doubt.
- "Volume 1": drop it unless volume 2 is already published, because it promises a sequel.
- "Best gift": an unprovable claim.

 Suggested subtitle: "A Hands-On Activity Book for Kids Ages 3–5".
