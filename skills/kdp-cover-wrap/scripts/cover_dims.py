#!/usr/bin/env python3
"""KDP full-wrap cover dimensions and zones, with an optional guide overlay on an existing cover PDF.

Paperback (KDP help, late 2026): width = 0.125 + back trim + spine + front trim + 0.125; height = trim + 0.25;
spine = pages x paper thickness. Hardcover: KDP does not publish the case-wrap formula; this uses the estimate most
calculators share (15 mm wrap, boards 5 mm wider and 6 mm taller than the trim, spine = pages x thickness + 0.189 in,
10 mm hinge). Pass --cover-size from KDP's template to override it. Confirm all figures on kdp.amazon.com.

The overlay needs PyMuPDF (pip install pymupdf); the numbers alone need only the standard library.
"""
import argparse
import json
import sys

PAPER = {"white": 0.002252, "cream": 0.0025, "standard-color": 0.002252, "premium-color": 0.002347}


def size(s):
    w, h = s.lower().replace(" ", "").split("x")
    return float(w), float(h)


def zones(fmt, trim, pages, paper, cover_size=None):
    tw, th = trim
    if fmt == "paperback":
        edge, hinge, bw, bh = 0.125, 0.0, tw, th
        spine = pages * PAPER[paper]
        W, H = 2 * edge + 2 * bw + spine, bh + 2 * edge
        safe = 0.125
        source = "KDP paperback formula"
    else:
        edge, hinge, bw, bh = 0.591, 0.394, tw + 0.197, th + 0.236
        spine = pages * PAPER[paper] + 0.189
        W, H = 2 * edge + 2 * bw + spine, bh + 2 * edge
        safe = 0.25
        source = "third-party hardcover estimate: confirm with KDP's template"
    if cover_size:
        W, H = cover_size
        spine = W - 2 * edge - 2 * bw
        source = "KDP template size"
    back = (edge, edge + bw)
    spine_x = (back[1], back[1] + spine)
    front = (spine_x[1], spine_x[1] + bw)
    barcode_r = back[1] - hinge - 0.25
    return {
        "format": fmt, "source": source, "total_in": [round(W, 4), round(H, 4)], "spine_in": round(spine, 4),
        "spine_text_allowed": fmt == "hardcover" or pages > 79,
        "back_x": [round(v, 4) for v in back], "spine_x": [round(v, 4) for v in spine_x],
        "front_x": [round(v, 4) for v in front], "edge_or_wrap_in": edge, "hinge_in": hinge,
        "text_safe_from_outer_edge_in": round(edge + safe, 4),
        "front_safe_x": [round(front[0] + hinge + safe, 4), round(front[1] - safe, 4)],
        "back_safe_x": [round(back[0] + safe, 4), round(back[1] - hinge - safe, 4)],
        "spine_text_x": [round(spine_x[0] + 0.0625, 4), round(spine_x[1] - 0.0625, 4)],
        "barcode_box_in": {"x": [round(barcode_r - 2.0, 4), round(barcode_r, 4)],
                           "y_from_bottom": [round(edge + 0.25, 4), round(edge + 1.45, 4)]},
    }


def overlay(z, cover, out):
    import pymupdf
    doc = pymupdf.open(cover)
    page = doc[0]
    IN = 72.0
    H = page.rect.height
    W_exp, H_exp = z["total_in"]
    if abs(page.rect.width / IN - W_exp) > 0.01 or abs(H / IN - H_exp) > 0.01:
        print(f"note: cover is {page.rect.width / IN:.3f} x {H / IN:.3f} in, zones are for {W_exp} x {H_exp} in",
              file=sys.stderr)
    shape = page.new_shape()

    def vline(x, col):
        shape.draw_line((x * IN, 0), (x * IN, H)); shape.finish(color=col, width=1.2)

    def rect(x0, y0, x1, y1, col):
        shape.draw_rect(pymupdf.Rect(x0 * IN, y0 * IN, x1 * IN, y1 * IN)); shape.finish(color=col, width=1.2)

    e = z["edge_or_wrap_in"]
    rect(e, e, W_exp - e, H_exp - e, (1, 0, 0))                                  # trim / board edge
    s = z["text_safe_from_outer_edge_in"]
    rect(s, s, W_exp - s, H_exp - s, (1, 0.5, 0))                                # outer text-safe line
    for x in z["spine_x"]:
        vline(x, (0, 0, 1))                                                       # folds
    if z["hinge_in"]:
        vline(z["spine_x"][0] - z["hinge_in"], (1, 0, 1)); vline(z["spine_x"][1] + z["hinge_in"], (1, 0, 1))
    bx0, bx1 = z["barcode_box_in"]["x"]
    yb0, yb1 = z["barcode_box_in"]["y_from_bottom"]
    rect(bx0, H_exp - yb1, bx1, H_exp - yb0, (0, 0.6, 0))                         # barcode box
    shape.commit()
    page.get_pixmap(dpi=60).save(out)
    issues = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for sp in ln["spans"]:
                t = sp["text"].strip()
                if not t:
                    continue
                x0, y0, x1, y1 = (v / IN for v in sp["bbox"])
                if x1 > bx0 and x0 < bx1 and y1 > H_exp - yb1 and y0 < H_exp - yb0:
                    issues.append(f"text in the barcode box: {t[:30]!r}")
                in_spine = x1 > z["spine_x"][0] and x0 < z["spine_x"][1]
                if in_spine and (x0 < z["spine_text_x"][0] or x1 > z["spine_text_x"][1]):
                    issues.append(f"spine text too close to a fold: {t[:30]!r}")
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--format", choices=["paperback", "hardcover"], required=True)
    ap.add_argument("--trim", type=size, required=True)
    ap.add_argument("--pages", type=int, required=True)
    ap.add_argument("--paper", choices=sorted(PAPER), default="white")
    ap.add_argument("--cover-size", type=size)
    ap.add_argument("--overlay", help="existing cover PDF to draw the zones on")
    ap.add_argument("--out", default="cover_guides.png")
    a = ap.parse_args()
    z = zones(a.format, a.trim, a.pages, a.paper, a.cover_size)
    print(json.dumps(z, indent=2))
    if a.overlay:
        issues = overlay(z, a.overlay, a.out)
        print(f"overlay written to {a.out}")
        for i in issues:
            print("issue:", i)


if __name__ == "__main__":
    main()
