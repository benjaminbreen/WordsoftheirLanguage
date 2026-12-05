"""Pilot: can cheap visual triage find word lists in untranscribed manuscript page images?

Corpus: whaling logbooks and journals on the Internet Archive (New Bedford Whaling Museum, Providence
Public Library Nicholson collection, Nantucket Historical Association): data/work/logbooks/items.json.

  sample  choose items (fixed seed), record page counts
  fetch   download 400px page thumbnails to data/raw/logbooks/thumbs/<item>/<leaf>.jpg
  sheets  build contact sheets (12 pages each, numbered cells), planting known word-list pages at random
          positions; write the key to data/work/logbooks/pilot/manifest.json (not shown to the readers)

The readers (agents) see only sheets and report cell numbers that look like word lists.
"""
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image, ImageDraw, ImageFont

W = "data/work/logbooks"
P = f"{W}/pilot"
THUMBS = "data/raw/logbooks/thumbs"
UA = {"User-Agent": "WordesOfTheirLanguage research"}
KNOWN = ["ms220log212", "KWM-72"]          # catalogue says these hold language material
PLANTS = ["data/work/extract3/dudley_img/159.jpg"] + [f"data/work/voc_register/gollenesse/img/{s}.jpg"
                                                       for s in ("0372", "0384", "0396", "0408", "0420", "0431")]
COLS, ROWS, CW, CH = 4, 3, 400, 560


def npages(ident):
    files = requests.get(f"https://archive.org/metadata/{ident}", headers=UA, timeout=60).json()["files"]
    sd = next((f["name"] for f in files if f["name"].endswith("_scandata.xml")), None)
    if not sd:
        return 0
    return len(re.findall(r"<page ", requests.get(f"https://archive.org/download/{ident}/{sd}", headers=UA, timeout=120).text))


def sample(n=10, seed=3):
    items = json.load(open(f"{W}/items.json"))
    pool = [d["identifier"] for d in items if d.get("imagecount") and 100 <= int(d["imagecount"]) <= 300
            and d["identifier"] not in KNOWN]
    random.Random(seed).shuffle(pool)
    chosen = [dict(id=i, pages=npages(i), kind="random") for i in pool[:n]]
    chosen += [dict(id=i, pages=npages(i), kind="catalogue-flagged") for i in KNOWN]
    os.makedirs(P, exist_ok=True)
    json.dump(chosen, open(f"{P}/sample.json", "w"), indent=1)
    for c in chosen:
        print(c)
    print(sum(c["pages"] for c in chosen), "pages")


def get(args):
    ident, leaf = args
    p = f"{THUMBS}/{ident}/{leaf:04d}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 500:
        return 1
    try:
        r = requests.get(f"https://archive.org/download/{ident}/page/n{leaf}_w400.jpg", headers=UA, timeout=90)
        if r.status_code == 200 and len(r.content) > 500:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(r.content)
            return 1
    except requests.RequestException:
        pass
    return 0


def fetch():
    jobs = [(c["id"], leaf) for c in json.load(open(f"{P}/sample.json")) for leaf in range(c["pages"])]
    with ThreadPoolExecutor(6) as ex:
        ok = sum(ex.map(get, jobs))
    print(ok, "of", len(jobs), "thumbnails")


def sheets(seed=5):
    rng = random.Random(seed)
    pages = [dict(id=c["id"], leaf=leaf, path=f"{THUMBS}/{c['id']}/{leaf:04d}.jpg")
             for c in json.load(open(f"{P}/sample.json")) for leaf in range(c["pages"])]
    pages = [p for p in pages if os.path.exists(p["path"])]
    for path in PLANTS:                       # planted positives, at random positions
        pages.insert(rng.randrange(len(pages)), dict(id="PLANT", leaf=os.path.basename(path), path=path))
    os.makedirs(f"{P}/sheets", exist_ok=True)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
    except OSError:
        font = ImageFont.load_default()
    manifest, per = [], COLS * ROWS
    for s in range(0, len(pages), per):
        sheet = Image.new("RGB", (COLS * CW, ROWS * CH), "white")
        d = ImageDraw.Draw(sheet)
        for k, pg in enumerate(pages[s:s + per]):
            im = Image.open(pg["path"]).convert("RGB")
            im.thumbnail((CW - 8, CH - 8))
            x, y = (k % COLS) * CW + 4, (k // COLS) * CH + 4
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + 54, y + 38], fill="yellow")
            d.text((x + 6, y + 3), str(k + 1), fill="black", font=font)
            manifest.append(dict(sheet=s // per, cell=k + 1, id=pg["id"], leaf=pg["leaf"]))
        sheet.save(f"{P}/sheets/s{s // per:04d}.jpg", quality=82)
    json.dump(manifest, open(f"{P}/manifest.json", "w"))
    print(len(pages), "pages on", (len(pages) + per - 1) // per, "sheets;", len(PLANTS), "planted")


if __name__ == "__main__":
    {"sample": sample, "fetch": fetch, "sheets": sheets}[sys.argv[1]]()
