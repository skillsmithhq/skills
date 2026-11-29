#!/usr/bin/env python3
"""Preflight a KDP print book (interior and/or cover PDF) before upload.

Checks the things KDP's reviewer and printer reject or print badly: page size, bleed, page count, embedded fonts,
text too close to the trim or gutter, low-resolution images, cover size, spine text near the folds, text on
hardcover hinges, and a busy barcode area. Exit code 0 = no failures, 1 = at least one failure, 2 = bad usage.

Needs Python 3.9+ and PyMuPDF (`pip install pymupdf`). Nothing is uploaded anywhere.

Figures used (from KDP's help pages, late 2026; KDP can change them, so confirm on kdp.amazon.com):
  bleed: +0.125 in on the outside edge and +0.125 in top and bottom (page = trim + 0.125 w, + 0.25 h)
  outside margin: 0.25 in without bleed, 0.375 in with bleed
  gutter (inside) margin by page count: 24-150 0.375, 151-300 0.5, 301-500 0.625, 501-700 0.75, 701-828 0.875
  paper thickness per page (in): white 0.002252, cream 0.0025, standard colour 0.002252, premium colour 0.002347
  paperback cover: 0.125 in bleed on all sides; spine text only above 79 pages (80+); keep spine text 0.0625 in off folds
  barcode: about 2 x 1.2 in, bottom right of the back cover
  hardcover: 75-550 pages; KDP does not publish its case-wrap formula, so pass --cover-size from KDP's template
"""
import argparse
import json
import math
import sys

try:
    import pymupdf
except ImportError:  # older PyMuPDF
    try:
        import fitz as pymupdf
    except ImportError:
        sys.exit("PyMuPDF is required: pip install pymupdf")

IN = 72.0
PAPER = {"white": 0.002252, "cream": 0.0025, "standard-color": 0.002252, "premium-color": 0.002347}
GUTTER = [(150, 0.375), (300, 0.5), (500, 0.625), (700, 0.75), (828, 0.875)]
TOL = 0.01 * IN

results = []


def report(level, check, detail=""):
    results.append({"level": level, "check": check, "detail": detail})


def gutter_for(pages):
    for hi, g in GUTTER:
        if pages <= hi:
            return g
    return GUTTER[-1][1]


def parse_size(s):
    try:
        w, h = s.lower().replace(" ", "").split("x")
        return float(w), float(h)
    except ValueError:
        raise SystemExit(f"bad size '{s}': use WIDTHxHEIGHT in inches, for example 8.5x11")


def image_dpis(page):
    out = []
    for info in page.get_image_info():
        x0, y0, x1, y1 = info["bbox"]
        w_in, h_in = (x1 - x0) / IN, (y1 - y0) / IN
        if w_in <= 0.05 or h_in <= 0.05:
            continue
        out.append(min(info["width"] / w_in, info["height"] / h_in))
    return out


def text_spans(page):
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for sp in ln["spans"]:
                if sp["text"].strip():
                    yield sp


def check_interior(path, a):
    doc = pymupdf.open(path)
    n = len(doc)
    tw, th = a.trim
    lo, hi = (75, 550) if a.format == "hardcover" else (24, 828)
    if n < lo or n > hi:
        report("FAIL", "Page count", f"{n} pages; KDP {a.format} needs {lo}-{hi}")
    else:
        report("PASS", "Page count", f"{n} pages ({a.format} range {lo}-{hi})")
    if n % 2:
        report("WARN", "Odd page count", "KDP adds a blank page at the end; add your own if the last page matters")

    pw, ph = (tw + 0.125, th + 0.25) if a.bleed else (tw, th)
    bad = [i + 1 for i, p in enumerate(doc) if abs(p.rect.width - pw * IN) > TOL or abs(p.rect.height - ph * IN) > TOL]
    if bad:
        p = doc[bad[0] - 1].rect
        report("FAIL", "Page size", f"expected {pw:.3f} x {ph:.3f} in; pages {bad[:10]} are "
                                    f"{p.width / IN:.3f} x {p.height / IN:.3f} in")
    else:
        report("PASS", "Page size", f"every page {pw:.3f} x {ph:.3f} in ({'with' if a.bleed else 'no'} bleed)")

    unembedded = set()
    for p in doc:
        for f in p.get_fonts():
            if f[1] in ("n/a", ""):
                unembedded.add(f[3])
    if unembedded:
        report("FAIL", "Fonts embedded", f"not embedded: {sorted(unembedded)}")
    else:
        report("PASS", "Fonts embedded")
    names = {}
    for p in doc:
        for f in p.get_fonts():
            base = f[3].split("+")[-1]
            names.setdefault(base, set()).add(f[0])
    if a.expect_fonts and len(names) < a.expect_fonts:
        report("WARN", "Distinct fonts", f"{len(names)} distinct fonts found, expected {a.expect_fonts}: "
                                         f"{sorted(names)}. Two font files with the same internal name are merged "
                                         "into one; rename them")

    outside = 0.375 if a.bleed else 0.25
    gut = gutter_for(n)
    issues = []
    for i, p in enumerate(doc):
        num = i + 1
        recto = num % 2 == 1
        tx0 = 0 if (recto or not a.bleed) else 0.125 * IN      # trim box on the bleed page
        tx1 = tx0 + tw * IN
        ty0 = (0.125 * IN) if a.bleed else 0
        ty1 = ty0 + th * IN
        left_min = gut if recto else outside
        right_min = outside if recto else gut
        for sp in text_spans(p):
            x0, y0, x1, y1 = sp["bbox"]
            d = {"left": (x0 - tx0) / IN, "right": (tx1 - x1) / IN, "top": (y0 - ty0) / IN, "bottom": (ty1 - y1) / IN}
            need = {"left": left_min, "right": right_min, "top": outside, "bottom": outside}
            for side, v in d.items():
                if v < need[side] - 0.005:
                    issues.append(f"p{num} {side} {v:.3f}<{need[side]} in: {sp['text'][:30]!r}")
                    break
    if issues:
        report("FAIL", "Text inside margins", f"{len(issues)} spans; first: " + "; ".join(issues[:6]))
    else:
        report("PASS", "Text inside margins", f"outside {outside} in, gutter {gut} in for {n} pages")

    dpis = [(i + 1, d) for i, p in enumerate(doc) for d in image_dpis(p)]
    low = [(pg, round(d)) for pg, d in dpis if d < a.min_dpi]
    if low:
        report("FAIL" if min(d for _, d in low) < 200 else "WARN", "Image resolution",
               f"{len(low)} images under {a.min_dpi} DPI, e.g. {low[:8]}")
    elif dpis:
        report("PASS", "Image resolution", f"lowest {min(d for _, d in dpis):.0f} DPI")
    small = sorted({(i + 1) for i, p in enumerate(doc) for sp in text_spans(p) if sp["size"] < 7})
    if small:
        report("WARN", "Small text", f"text under 7 pt on pages {small[:15]}")
    return n


def plain(page, rect):
    pix = page.get_pixmap(dpi=40, clip=rect)
    s, n = pix.samples, pix.n
    for ch in range(min(3, n)):
        vals = s[ch::n]
        m = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals))
        if sd > 3:
            return False
    return True


def check_cover(path, a, pages):
    doc = pymupdf.open(path)
    if len(doc) != 1:
        report("FAIL", "Cover page count", f"cover PDF must have exactly 1 page, has {len(doc)}")
    page = doc[0]
    W, H = page.rect.width / IN, page.rect.height / IN
    tw, th = a.trim
    thick = PAPER[a.paper]
    if a.format == "paperback":
        spine = pages * thick
        exp = (0.125 * 2 + 2 * tw + spine, th + 0.25)
        wrap, hinge, back_w = 0.125, 0.0, tw
        src = "KDP paperback formula"
    else:
        spine = pages * thick + 0.189
        exp = (2 * 0.591 + 2 * (tw + 0.197) + spine, th + 0.236 + 2 * 0.591)
        wrap, hinge, back_w = 0.591, 0.394, tw + 0.197
        src = "third-party hardcover estimate (KDP does not publish it)"
    if a.cover_size:
        exp = a.cover_size
        src = "size you passed from KDP's template"
        spine = exp[0] - 2 * wrap - 2 * back_w
    if abs(W - exp[0]) > 0.01 or abs(H - exp[1]) > 0.01:
        lvl = "FAIL" if a.format == "paperback" or a.cover_size else "WARN"
        report(lvl, "Cover size", f"{W:.3f} x {H:.3f} in; expected {exp[0]:.3f} x {exp[1]:.3f} in ({src})")
    else:
        report("PASS", "Cover size", f"{W:.3f} x {H:.3f} in, spine {spine:.3f} in ({src})")
    if a.format == "hardcover" and not a.cover_size:
        report("WARN", "Hardcover template", "download KDP's hardcover cover template for this trim, page count and "
                                             "paper, then rerun with --cover-size WxH")

    sx0 = (wrap + back_w) * IN
    sx1 = sx0 + spine * IN
    edge = (wrap + (0.25 if a.format == "hardcover" else 0.125)) * IN
    bad = []
    spine_text = False
    for sp in text_spans(page):
        x0, y0, x1, y1 = sp["bbox"]
        on_spine = x1 > sx0 and x0 < sx1
        if on_spine:
            spine_text = True
            if x0 < sx0 + 0.0625 * IN or x1 > sx1 - 0.0625 * IN:
                bad.append(f"spine text within 0.0625 in of a fold: {sp['text'][:25]!r}")
        elif hinge and sx0 - hinge * IN < x1 and x0 < sx1 + hinge * IN:
            bad.append(f"text on a hinge: {sp['text'][:25]!r}")
        if x0 < edge or y0 < edge or x1 > page.rect.width - edge or y1 > page.rect.height - edge:
            bad.append(f"text too close to the outer edge: {sp['text'][:25]!r}")
    if a.format == "paperback" and spine_text and pages <= 79:
        bad.append(f"spine text on a {pages}-page book (KDP allows spine text only above 79 pages)")
    if bad:
        report("FAIL", "Cover text placement", "; ".join(bad[:8]))
    else:
        report("PASS", "Cover text placement", "clear of edges, folds" + (" and hinges" if hinge else ""))

    bx1 = sx0 - (hinge + 0.25) * IN
    by1 = page.rect.height - (wrap + 0.25) * IN
    if plain(page, pymupdf.Rect(bx1 - 2 * IN, by1 - 1.2 * IN, bx1, by1)):
        report("PASS", "Barcode area", "2 x 1.2 in bottom right of the back cover is plain")
    else:
        report("WARN", "Barcode area", "something is drawn where KDP prints the barcode; it will be covered by a "
                                       "white box. Keep that area plain")
    dpis = image_dpis(page)
    if dpis and min(dpis) < a.min_dpi:
        report("WARN" if min(dpis) >= 200 else "FAIL", "Cover image resolution", f"lowest {min(dpis):.0f} DPI")
    elif dpis:
        report("PASS", "Cover image resolution", f"lowest {min(dpis):.0f} DPI")
    if any(f[1] in ("n/a", "") for f in page.get_fonts()):
        report("FAIL", "Cover fonts embedded")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--format", choices=["paperback", "hardcover"], required=True)
    ap.add_argument("--trim", required=True, type=parse_size, help="trim size in inches, e.g. 8.5x11")
    ap.add_argument("--bleed", action="store_true", help="interior uses bleed")
    ap.add_argument("--paper", choices=sorted(PAPER), default="white")
    ap.add_argument("--interior")
    ap.add_argument("--cover")
    ap.add_argument("--pages", type=int, help="page count (needed for --cover without --interior)")
    ap.add_argument("--cover-size", type=parse_size, help="full cover size from KDP's template, e.g. 18.462x12.418")
    ap.add_argument("--min-dpi", type=int, default=300)
    ap.add_argument("--expect-fonts", type=int, help="number of distinct fonts you meant to use")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.interior and not a.cover:
        ap.error("give --interior and/or --cover")
    pages = a.pages
    if a.interior:
        pages = check_interior(a.interior, a)
    if a.cover:
        if not pages:
            ap.error("--cover needs --interior or --pages")
        check_cover(a.cover, a, pages)
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            mark = {"PASS": "ok  ", "WARN": "warn", "FAIL": "FAIL"}[r["level"]]
            print(f"[{mark}] {r['check']}" + (f": {r['detail']}" if r["detail"] else ""))
    sys.exit(1 if any(r["level"] == "FAIL" for r in results) else 0)


if __name__ == "__main__":
    main()
