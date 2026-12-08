#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pymupdf"]
# ///
"""Crop shipping labels from PDFs and place them on A6 pages (see README.md)."""
import glob
import os
import sys
import tempfile

import pymupdf

MM = 72 / 25.4
A6 = (105 * MM, 148 * MM)
MARGIN = 6 * MM
PAD = 1 * MM
DPI = 100
CELL = 8  # px; ~2 mm at 100 dpi. Cells within 1 empty cell merge: gaps < ~5 mm.
THRESH = 200


def label_box(page):
    """Bounding rect (page coords, pt) of the largest non-white block, or None."""
    k = DPI / 72
    pix = page.get_pixmap(matrix=pymupdf.Matrix(k, k), colorspace=pymupdf.csGRAY, alpha=False)
    w, h, s = pix.width, pix.height, pix.samples
    cw, ch = -(-w // CELL), -(-h // CELL)
    on = set()
    for y in range(h):
        row = s[y * w:(y + 1) * w]
        for cx in range(cw):
            if min(row[cx * CELL:(cx + 1) * CELL]) < THRESH:
                on.add((cx, y // CELL))
    # dilate by one cell, then flood-fill connected components
    grown = {(x + dx, y + dy) for x, y in on for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    seen, best, best_area = set(), None, 0
    for start in grown:
        if start in seen:
            continue
        seen.add(start)
        stack, xs, ys = [start], [], []
        while stack:
            x, y = stack.pop()
            if (x, y) in on:
                xs.append(x)
                ys.append(y)
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in grown and n not in seen:
                    seen.add(n)
                    stack.append(n)
        if not xs:
            continue
        area = (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
        if area > best_area:
            best_area, best = area, (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    if best is None:
        return None
    # tighten to the real ink extent inside the winning cell box
    x0, y0, x1, y1 = best[0] * CELL, best[1] * CELL, min(best[2] * CELL, w), min(best[3] * CELL, h)
    ink = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if s[y * w + x] < THRESH]
    # ponytail: pixel list over the winning block only; fine at 100 dpi
    px = [p[0] for p in ink]
    py = [p[1] for p in ink]
    r = pymupdf.Rect(min(px), min(py), max(px) + 1, max(py) + 1) / k
    r = pymupdf.Rect(r.x0 - PAD, r.y0 - PAD, r.x1 + PAD, r.y1 + PAD)
    return r & page.rect


def convert(src_path, dst_path):
    """Write dst_path; return a list of (placed_rect, rotate, clip) per placed page."""
    src = pymupdf.open(src_path)
    out = pymupdf.open()
    res = []
    for pno, page in enumerate(src):
        box = label_box(page)
        if box is None:
            print(f"{src_path}: page {pno + 1}: no content found, skipped", file=sys.stderr)
            continue
        aw, ah = A6[0] - 2 * MARGIN, A6[1] - 2 * MARGIN
        s_as = min(aw / box.width, ah / box.height)
        s_rot = min(aw / box.height, ah / box.width)
        rot = s_rot > s_as
        sc = s_rot if rot else s_as
        w, h = (box.height, box.width) if rot else (box.width, box.height)
        w, h = w * sc, h * sc
        top = (A6[1] - h) / 2
        rect = pymupdf.Rect(MARGIN, top, MARGIN + w, top + h)
        t = out.new_page(width=A6[0], height=A6[1])
        t.show_pdf_page(rect, src, pno, clip=box, rotate=-90 if rot else 0)
        res.append((rect, -90 if rot else 0, box))
    if res:
        out.save(dst_path)
    return res


def selftest():
    d = tempfile.mkdtemp()

    def make(name, draw):
        doc = pymupdf.open()
        draw(doc.new_page(width=595, height=842))
        p = os.path.join(d, name + ".pdf")
        doc.save(p)
        return p

    def vec(page, x, y, w, h, text="LABEL"):
        page.draw_rect(pymupdf.Rect(x, y, x + w, y + h), width=3)
        page.insert_text((x + 15, y + h / 2), text, fontsize=24)

    def check(path, rotated, name):
        (rect, rot, box), = convert(path, path[:-4] + "_A6.pdf")
        out = pymupdf.open(path[:-4] + "_A6.pdf")[0]
        assert abs(out.rect.width - A6[0]) < 0.5 and abs(out.rect.height - A6[1]) < 0.5, name
        assert abs(rect.x0 - MARGIN) < 0.5 * MM, name
        assert abs((rect.y0 + rect.y1) / 2 - A6[1] / 2) < 0.5 * MM, name
        assert (rot != 0) == rotated, f"{name}: rotation {rot}"
        print(f"ok {name}: rotate={rot} rect_mm={[round(v / MM, 1) for v in rect]}")
        return rect, box, out

    # (1) raster label, portrait 60x100 mm -> as-is
    def raster(page):
        pix = pymupdf.Pixmap(pymupdf.csGRAY, pymupdf.IRect(0, 0, 60, 100))
        pix.set_rect(pix.irect, (20,))
        page.insert_image(pymupdf.Rect(100, 200, 100 + 60 * MM, 200 + 100 * MM), pixmap=pix)

    check(make("raster", raster), False, "raster portrait")

    # (2) vector label, landscape 100x60 mm with text -> rotated clockwise
    p = make("vector", lambda pg: vec(pg, 100, 200, 100 * MM, 60 * MM))
    _, _, out = check(p, True, "vector landscape")
    dirs = {ln["dir"] for b in out.get_text("dict")["blocks"] if "lines" in b for ln in b["lines"]}
    assert dirs == {(0.0, 1.0)}, f"text direction {dirs}: not clockwise"  # downwards = 90 deg cw

    # (3) portrait vector label + far instruction line above + footer below
    def noisy(pg):
        vec(pg, 100, 200, 60 * MM, 100 * MM)
        pg.insert_text((50, 40), "Instruction: cut along the line", fontsize=10)
        pg.insert_text((50, 820), "Footer 1/1", fontsize=10)

    _, box, _ = check(make("noisy", noisy), False, "portrait + extra text")
    assert abs(box.width - (60 * MM + 3 + 2 * PAD)) < 3 and abs(box.height - (100 * MM + 3 + 2 * PAD)) < 3, box

    # blank page: skipped, nothing written
    assert convert(make("blank", lambda pg: None), os.path.join(d, "blank_A6.pdf")) == []

    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "*.pdf"))):
        (rect, rot, _), = convert(f, os.path.join(d, os.path.basename(f)[:-4] + "_A6.pdf"))
        assert abs(rect.x0 - MARGIN) < 0.5 * MM and rot != 0, f
        print(f"ok {os.path.basename(f)}: rotate={rot} rect_mm={[round(v / MM, 1) for v in rect]}")
    print("selftest passed")


def main(args):
    if args == ["--selftest"]:
        return selftest()
    if not args:
        sys.exit("usage: a6-label-cropper.py file.pdf [more.pdf ...] | --selftest")
    for f in args:
        if f.endswith("_A6.pdf"):
            continue
        dst = f[:-4] + "_A6.pdf" if f.lower().endswith(".pdf") else f + "_A6.pdf"
        for rect, rot, _ in convert(f, dst):
            print(f"{dst}: rotate={rot} rect_mm={[round(v / MM, 1) for v in rect]}")


if __name__ == "__main__":
    main(sys.argv[1:])
