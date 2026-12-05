"""Steere's Formosa table (IA jstor-196353, leaves 24-33) is printed sideways and its OCR is unusable.

This step (run after scans.py for the formosa_* tables):
  1. rotates the page images for those leaves upright (once);
  2. drops line boxes matched on those leaves (they are chance matches) and swaps page width/height;
  3. assigns every table entry to its page from the gloss order recorded in
     data/work/accuracy/steere_pagemap.json, written to the scan record as entry_pages {n: page index}.
"""
import csv
import glob
import json
import os

from PIL import Image

ROT = set(range(24, 34))
IMG = "site/public/scans/formosa"
MARK = f"{IMG}/.rotated"


def norm(g):
    return g.strip().strip(".,").lower()


def main():
    if not os.path.exists(MARK):
        for leaf in ROT:
            for s in (900, 1800):
                p = f"{IMG}/{leaf:04d}-{s}.webp"
                Image.open(p).rotate(-90, expand=True).save(p, "WEBP", quality=78, method=6)  # clockwise
        open(MARK, "w").write("leaves 24-33 rotated 90 degrees clockwise\n")
    flat = [(pg["leaf"], norm(g)) for pg in json.load(open("data/work/accuracy/steere_pagemap.json")) for g in pg["glosses"]]
    for f in sorted(glob.glob("data/site/scans/formosa_*.json")):
        d = json.load(open(f))
        tid = d["table"]
        leaf_idx = {p["leaf"]: i for i, p in enumerate(d["pages"])}
        if not d.get("rotated"):
            for p in d["pages"]:
                if p["leaf"] in ROT:
                    p["w"], p["h"] = p["h"], p["w"]
            d["rotated"] = True
        d["boxes"] = {n: b for n, b in d["boxes"].items() if d["pages"][b["page"]]["leaf"] not in ROT}
        rows = list(csv.DictReader(open(f"data/work/extract3/split/{tid}.entries.csv", encoding="utf-8")))
        ptr, leaf, pages = 0, 24, {}
        for i, r in enumerate(rows, 1):
            if not r["section_heading"].startswith("Six Lists"):
                continue  # the short lists and sentences are on upright pages and have boxes
            g = norm(r["gloss_as_printed"])
            for j in range(ptr, min(len(flat), ptr + 12)):
                if flat[j][1] == g:
                    ptr, leaf = j + 1, flat[j][0]
                    break
            if leaf in leaf_idx:
                pages[str(i)] = leaf_idx[leaf]
        d["entry_pages"] = pages
        json.dump(d, open(f, "w"), indent=1)
        print(tid, len(pages), "entries assigned to pages;", len(d["boxes"]), "line boxes kept")


if __name__ == "__main__":
    main()
