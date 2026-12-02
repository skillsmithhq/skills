#!/usr/bin/env python3
"""Check an Amazon KDP book listing (title, subtitle, author, description, keywords, categories) before publishing.

Input is a JSON file:
  {"title": "...", "subtitle": "...", "author": "...", "cover_title": "...",
   "description": "... (KDP-supported HTML allowed) ...", "keywords": ["...", ...], "categories": ["...", ...]}
Only "title" and "description" are required. Exit code 0 = no failures, 1 = at least one failure, 2 = bad usage.

Figures and rules used (KDP help pages, checked 2026-12-02; KDP can change them, so confirm on kdp.amazon.com):
  title + subtitle together fewer than 200 characters                    (Metadata Guidelines for Books, G201097560)
  no sales-rank or promotion references ("bestselling", "free") and no HTML in title, subtitle, author or keywords
  description: at most 4000 characters, HTML tags included               (Write a Book Description, G201189630)
  description HTML: only b, br, em, h1-h6, i, li, ol, p, u, ul
  description must not contain URLs, emails, phone numbers, reviews or testimonials, review requests, prices,
    availability or time-sensitive information                          (G201097560)
  keywords: up to 7 (G201298500). The 50-character box limit is the KDP form's, not stated in the help pages.
  categories: up to 3                                                     (KDP Categories, G200652170)
It cannot judge trademarks, other authors' names or whether a claim is true: those stay manual checks.
Standard library only. Nothing is sent anywhere.
"""
import argparse
import json
import re
import sys

TITLE_MAX = 199
DESC_MAX = 4000
KEYWORDS_MAX = 7
KEYWORD_CHARS = 50
CATEGORIES_MAX = 3
TAGS = {"b", "br", "em", "h1", "h2", "h3", "h4", "h5", "h6", "i", "li", "ol", "p", "u", "ul"}

RANK = r"best[\s-]?sell(?:ing|er)s?|#\s?1\b|number one|top[\s-]rated|award[\s-]winning"
PROMO = r"(?<![-\w])free\b(?!-)|\bon sale\b|\bdiscount|\b\d+\s?% off\b|\blimited[\s-]time\b"
GENERIC = r"\b(notebook|journal|gifts?|books?)\b"
URL = r"https?://|www\.|\b[\w-]+\.(?:com|net|org|io|co|in|uk)\b"
EMAIL = r"[\w.+-]+@[\w-]+\.[\w.]+"
PHONE = r"(?:\+?\d[\d\s().-]{8,}\d)"
PRICE = r"(?:[$€£₹¥]\s?\d|\b\d+(?:\.\d\d)?\s?(?:USD|EUR|GBP|INR)\b|\bprice\b|\bonly \d)"
REVIEW_ASK = r"leave (?:us |me )?a review|please review|rate (?:this|the) book|review (?:it|this book) on amazon"
REVIEWS = r"\b\d(?:\.\d)?\s?stars?\b|★|\breviewers?\b|\btestimonial|\"[^\"]{10,}\"\s*[—-]\s*\w"
TIME = (r"\bcoming soon\b|\bnew release\b|\bjust released\b|\bout now\b|\bpre-?order\b|\bthis (?:week|month)\b|"
        r"\btoday only\b|\bnext (?:book|volume)\b|\bvolume 2\b|\bsequel\b|\bavailable (?:now|soon)\b")
CLAIMS = r"\bguarantee|\bproven\b|\bin \d+ days\b|\bclinically\b|\bscientifically\b|\bexclusive\b|\blimited edition\b|\bbonus\b|\bdeals?\b"

results = []


def report(level, check, detail=""):
    results.append({"level": level, "check": check, "detail": detail})


def hits(pattern, text):
    return sorted({m.group(0).strip() for m in re.finditer(pattern, text, re.I)})


def plain(text):
    return re.sub(r"<[^>]*>", " ", text)


def check_title(d):
    title, sub = d.get("title", "").strip(), d.get("subtitle", "").strip()
    n = len(title) + len(sub)
    if not title:
        report("fail", "Title", "title is empty")
        return
    report("fail" if n > TITLE_MAX else "pass", "Title + subtitle length",
           f"{n} characters (limit: fewer than 200)")
    both = f"{title} {sub}"
    for label, pat in (("sales-rank reference", RANK), ("promotion reference", PROMO)):
        h = hits(pat, both)
        if h:
            report("fail", f"Title/subtitle: {label}", ", ".join(h))
    if re.search(r"<[^>]+>", both):
        report("fail", "Title/subtitle: HTML", "HTML tags aren't allowed")
    if re.fullmatch(r"[\W_]+", title) or title.lower() in {"unknown", "n/a", "na", "blank", "none", "null"}:
        report("fail", "Title: placeholder", title)
    g = [w.lower() for w in re.findall(GENERIC, both, re.I)]
    rep = sorted({w for w in g if g.count(w) > 1})
    if rep:
        report("warn", "Title/subtitle: repeated generic words", ", ".join(rep))
    h = hits(CLAIMS, both)
    if h:
        report("warn", "Title/subtitle: claims to verify", ", ".join(h))
    cover = d.get("cover_title", "").strip()
    if cover:
        norm = lambda s: re.sub(r"[^\w]+", " ", s).strip().lower()
        report("pass" if norm(cover) == norm(title) else "fail", "Title matches cover",
               "" if norm(cover) == norm(title) else f"cover says '{cover}', title field says '{title}'")
    else:
        report("warn", "Title matches cover", "no cover_title given: compare the title field with the cover by eye")


def check_author(d):
    a = d.get("author", "")
    if a and re.search(r"<[^>]+>", a):
        report("fail", "Author: HTML", "HTML tags aren't allowed")


def check_description(d):
    desc = d.get("description", "")
    if not desc.strip():
        report("fail", "Description", "description is empty")
        return
    report("fail" if len(desc) > DESC_MAX else "pass", "Description length",
           f"{len(desc)} characters including tags (limit {DESC_MAX})")
    tags = re.findall(r"<\s*(/?)\s*([a-zA-Z0-9]+)[^>]*>", desc)
    bad = sorted({t for _, t in tags if t.lower() not in TAGS})
    report("fail" if bad else "pass", "Description HTML tags",
           f"unsupported: {', '.join(bad)}" if bad else "only supported tags")
    if re.search(r"<\s*>|<\s*><", desc):
        report("fail", "Description: empty brackets", "remove '<>'")
    for t in TAGS - {"br"}:
        o = len(re.findall(rf"<\s*{t}(?:\s[^>]*)?>", desc, re.I))
        c = len(re.findall(rf"<\s*/\s*{t}\s*>", desc, re.I))
        if o != c:
            report("warn", f"Description: unbalanced <{t}>", f"{o} opening, {c} closing")
    text = plain(desc)
    for level, label, pat in (
        ("fail", "URL or domain", URL), ("fail", "email address", EMAIL), ("fail", "phone number", PHONE),
        ("fail", "review request", REVIEW_ASK), ("warn", "review, rating or testimonial", REVIEWS),
        ("warn", "price or availability", PRICE), ("warn", "time-sensitive wording or future book", TIME),
        ("warn", "sales-rank or promotion wording", RANK + "|" + PROMO), ("warn", "claim to verify", CLAIMS),
    ):
        h = hits(pat, text)
        if h:
            report(level, f"Description: {label}", ", ".join(h[:8]))
    words = len(text.split())
    if words < 60:
        report("warn", "Description: very short", f"{words} words; KDP suggests about a 150-word opening paragraph")


def check_keywords(d):
    kws = d.get("keywords")
    if kws is None:
        report("warn", "Keywords", "none given: KDP allows up to 7")
        return
    kws = [k.strip() for k in kws]
    report("fail" if len(kws) > KEYWORDS_MAX else "pass", "Keyword count", f"{len(kws)} (limit {KEYWORDS_MAX})")
    if len(kws) < KEYWORDS_MAX:
        report("warn", "Keyword count", f"{KEYWORDS_MAX - len(kws)} keyword box(es) unused")
    title_words = {w.lower() for w in re.findall(r"\w+", d.get("title", "") + " " + d.get("subtitle", ""))}
    seen = set()
    for i, k in enumerate(kws, 1):
        if not k:
            report("warn", f"Keyword {i}", "empty")
            continue
        if len(k) > KEYWORD_CHARS:
            report("warn", f"Keyword {i}: length", f"{len(k)} characters; the KDP form box takes {KEYWORD_CHARS}")
        for label, pat in (("sales-rank reference", RANK), ("promotion reference", PROMO)):
            h = hits(pat, k)
            if h:
                report("fail", f"Keyword {i}: {label}", f"'{k}'")
        if re.search(r"<[^>]+>", k):
            report("fail", f"Keyword {i}: HTML", f"'{k}'")
        if k.lower() in seen:
            report("warn", f"Keyword {i}: duplicate", f"'{k}'")
        seen.add(k.lower())
        words = re.findall(r"\w+", k.lower())
        if words and all(w in title_words for w in words):
            report("warn", f"Keyword {i}: only title words", f"'{k}' repeats the title; a different phrase may reach more buyers")


def check_categories(d):
    cats = d.get("categories")
    if cats is None:
        return
    report("fail" if len(cats) > CATEGORIES_MAX else "pass", "Category count",
           f"{len(cats)} (limit {CATEGORIES_MAX})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("listing", help="listing JSON file")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args()
    try:
        with open(a.listing, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"cannot read listing: {e}", file=sys.stderr)
        return 2
    if not isinstance(d, dict):
        print("listing must be a JSON object", file=sys.stderr)
        return 2
    check_title(d)
    check_author(d)
    check_description(d)
    check_keywords(d)
    check_categories(d)
    fails = sum(r["level"] == "fail" for r in results)
    if a.json:
        print(json.dumps({"results": results, "fails": fails}, indent=2))
    else:
        for r in results:
            print(f"{r['level'].upper():5} {r['check']}" + (f": {r['detail']}" if r["detail"] else ""))
        warns = sum(r["level"] == "warn" for r in results)
        print(f"\n{fails} fail, {warns} warn. Trademarks, other authors' names and the truth of every claim "
              "are not checked by this script.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
