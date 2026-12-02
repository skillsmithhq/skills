---
name: kdp-niche-research
description: "Research which book to publish next on Amazon KDP, across marketplaces: demand and competition signals, royalty per copy after printing cost in each market, current KDP rules (publishing limits, AI disclosure, low-content limits, trademarks), seasonality, and how a new title supports the seller's existing books as a series. Produces a ranked shortlist with sources and one recommended book with full specs. Use when a KDP seller asks what to publish next, whether a niche is worth it, or how to price a print book."
---

# kdp-niche-research

## Instructions

1. **Learn the seller first.**
   - Books already live, with links or files.
   - Budget, and hours per week.
   - Skills: illustration, writing, code or layout.
   - Constraints: no camera, no outreach, language and country.
   - Formats they can produce.

   Read their existing books if they're available. A new title that reuses characters, art or tooling costs far less to make.
2. **Check current KDP rules before ranking anything.** Use kdp.amazon.com help pages and recent official announcements, and record the date checked for each rule:
   - publishing limits per format per period;
   - AI-generated content disclosure;
   - low-content book restrictions;
   - royalty rates and price thresholds per marketplace;
   - printing cost per format and page count;
   - which marketplaces offer which formats (for example, not every marketplace sells KDP paperbacks or hardcovers).
3. **Generate candidates from buyer behaviour,** not keyword tools alone:
   - Who buys: a parent for their own child, or a gift buyer.
   - The occasion: birthday, holiday, travel, a school milestone.
   - The price a buyer says yes to without thinking.

   Include candidates outside the seller's current niche, and judge them on evidence. Don't anchor on what already exists.
4. **For each candidate, collect evidence:**
   - Bestseller ranks of the top 10–20 competing titles in the main marketplaces, with dates.
   - Review counts.
   - Price bands.
   - How many recent titles are on the first page.
   - Search suggestions.
   - Seasonality (when demand peaks, and how long KDP takes to print and ship before then).

   Label anything estimated, such as sales inferred from rank, as an estimate.
5. **Work out the economics per marketplace.** Royalty = list price × rate − printing cost, using the rate and cost that apply at that price, page count and ink. A page-count or price change can drop the rate. Show where royalty goes negative or near zero.
6. **Check the risks:**
   - trademarked characters, brands or programme names;
   - copied puzzles or art;
   - claims the book can't support ("teaches reading in 7 days");
   - promises of sequels;
   - "exclusive" or "limited" claims about a print-on-demand book.
7. **Rank and recommend.** Score demand, competition, royalty, production effort and series fit. Recommend one book with:
   - title and subtitle;
   - format, trim, pages, ink and paper;
   - price per marketplace and royalty;
   - 7 keywords and 2 categories;
   - a description outline;
   - a production plan;
   - when to publish to catch the season.

   Give a blunt verdict on the weak candidates, too.

## Lessons from past runs

This skill keeps a short notes file so it doesn't repeat a mistake: `~/.claude/skill-lessons/kdp-niche-research.md` (on Windows, `%USERPROFILE%\.claude\skill-lessons\kdp-niche-research.md`). It lives outside the skill folder, so reinstalling or updating the skill keeps it.

- **If the file can't be read or written** because the agent may only touch the project folder, say so once and tell the user how to allow that folder (in Claude Code: `/add-dir ~/.claude/skill-lessons`, or a permission rule in settings). Then carry on without lessons; never claim they were applied.
- **At the start,** read the file if it exists and apply its lessons. A lesson never overrides the bundled scripts, KDP's current help pages or the user. If one conflicts with them, say so and remove it.
- **At the end,** add a lesson only when something taught a rule for future books: the user corrected the result, KDP rejected or flagged something this skill missed, or a printed proof showed a problem. Write one dated line with what happened and what to check next time, for example: `2026-12-05: the user rejected candidates that need new illustration; ask about art reuse before generating candidates.`
- Don't save facts about one book (title, page count, file paths), personal details, or anything the user hasn't confirmed. Those belong in the project's own notes.
- Keep the file under 30 lines. Merge similar lessons, and replace a lesson when a newer one contradicts it.
- Ask before creating the file the first time. After that, tell the user in one line whenever a lesson is added or removed.
- If a lesson would help every user of this skill (a KDP rule it doesn't know), suggest proposing it as a change to the skill itself.

## Inputs

- `seller`: existing books, budget, hours, skills, constraints.
- `markets` (optional): marketplaces to cover; default is all KDP print marketplaces.
- `deadline` (optional): a season or date to hit.

## Outputs

A report with a dated source for each figure. It covers the rules in force, a candidate table (evidence, royalty per marketplace, risks, score), one recommended book with full specs, and what would change the recommendation.

## Constraints

- Never state royalty rates, printing costs or KDP limits from memory as current. Fetch them, cite them, and date them.
- Never present rank-based sales estimates as actual sales.
- Never recommend copying an existing book's content, characters, title style or cover. Never recommend keyword stuffing, fake reviews, or using another author's name in keywords.
- Never promise sales or income.
- Flag anything that could mislead a buyer, even if KDP would accept it.

## Examples

### Example 1

Input: "I have one dinosaur ABC tracing book live. What should I publish next? I sell globally, and the holidays are coming."

Output (excerpt):
- **Rules in force (dated):** the weekly title limit, the AI disclosure requirement, and the price threshold below which the paperback royalty rate drops.
- **Candidate table:** a dinosaur scissor-skills book, a dot-to-dot book, a low-price mini activity book, and a premium hardcover. Each has competing ranks, review counts and royalty per marketplace.
- **Recommendation:** an 8.5 x 11 in scissor-skills book reusing the same dinosaur characters, published in the same series.
- **Timing:** published by early November, so print-on-demand delivery lands before mid-December.
