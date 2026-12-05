"""Edition files for the vocabularies in the Rob Roy journal (Nantucket Historical Association MS220 Log 212).

Input:  data/work/extract3/kygarnee_ms220.entries.csv (section_heading "leaf <n>")
Output: data/site/manuscripts/robroy_{haida,tlingit,newettee}.json and page images in
        site/public/scans/robroy/ (shared by the three tables).
"""
import csv
import io
import json
import os

import requests
from PIL import Image

IA, LEAVES = "ms220log212", [68, 69, 70, 71, 72]
IMG = "site/public/scans/robroy"
TABLES = {"robroy_haida": lambda l: l.startswith(("Kygarnee", "Kigarnee")),
          "robroy_tlingit": lambda l: l.startswith("Chatham"),
          "robroy_newettee": lambda l: l.startswith("Newettee")}

os.makedirs(IMG, exist_ok=True)
pages = []
for leaf in LEAVES:
    lg = f"{IMG}/{leaf:04d}-1800.webp"
    if not os.path.exists(lg):
        im = Image.open(io.BytesIO(requests.get(f"https://archive.org/download/{IA}/page/n{leaf}.jpg", timeout=300).content)).convert("RGB")
        for w in (900, 1800):
            im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f"{IMG}/{leaf:04d}-{w}.webp", quality=80)
    im = Image.open(lg)
    pages.append(dict(scan=str(leaf), w=im.width, h=im.height, sm=f"/scans/robroy/{leaf:04d}-900.webp", lg=f"/scans/robroy/{leaf:04d}-1800.webp"))
rows = list(csv.DictReader(open("data/work/extract3/kygarnee_ms220.entries.csv", encoding="utf-8")))
for tid, test in TABLES.items():
    entries = []
    for r in rows:
        if not test(r["form_language_label_as_printed"]) or not r["form_as_printed"].strip():
            continue
        leaf = int(r["section_heading"].split()[-1])
        entries.append(dict(n=len(entries) + 1, hw=r["form_as_printed"].strip(), gloss=r["gloss_as_printed"].strip(), en="",
                            note=r["note"].strip(), page=LEAVES.index(leaf)))
    data = dict(archive=dict(url=f"https://archive.org/details/{IA}", scan_url=f"https://archive.org/details/{IA}/page/n",
                             source="Internet Archive", rights="Nantucket Historical Association; image via Internet Archive"),
                pages=pages, entries=entries)
    json.dump(data, open(f"data/site/manuscripts/{tid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(tid, len(entries))
