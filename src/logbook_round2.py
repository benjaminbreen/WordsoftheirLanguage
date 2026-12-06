"""Logbook triage, round 2.

  flagged   thumbnails and contact sheets for logbooks whose catalogue entries mention language material
            (kind "language") or contact with speakers of other languages (kind "contact")
            -> data/work/logbooks/round2/
  recall    a random sample of pilot pages that no reader flagged, two to a sheet at 1000 px, for reading
            at legible size -> data/work/logbooks/recall/
"""
import json
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image, ImageDraw, ImageFont

import logbook_triage as lt

LANGUAGE = ["KWM-123", "KWM-243", "KWM-742", "NBW-1476", "dunbartonbarkofn00dunb", "maryesimmonsscho00mary_3",
            "journalofcanonic00cano", "ms10ab549", "sarahwhuntschoon00sara"]
CONTACT = ["KWM-1000", "KWM-366", "KWM-496", "KWM-720", "KWM-743", "KWM-549", "NBW-1298"]
R2, RC = f"{lt.W}/round2", f"{lt.W}/recall"
BIG = "data/raw/logbooks/w1000"


def flagged():
    os.makedirs(R2, exist_ok=True)
    chosen = [dict(id=i, pages=lt.npages(i), kind=k) for k, ids in (("language", LANGUAGE), ("contact", CONTACT)) for i in ids]
    json.dump(chosen, open(f"{R2}/sample.json", "w"), indent=1)
    for c in chosen:
        print(c)
    lt.P = R2
    lt.PLANTS = []
    lt.fetch()
    lt.sheets()


def big(args):
    ident, leaf = args
    p = f"{BIG}/{ident}/{leaf:04d}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 2000:
        return 1
    r = requests.get(f"https://archive.org/download/{ident}/page/n{leaf}_w1000.jpg", headers=lt.UA, timeout=120)
    if r.status_code == 200 and len(r.content) > 2000:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(r.content)
        return 1
    return 0


def recall(n=300, seed=11):
    man = json.load(open(f"{lt.P}/manifest.json"))
    flags = {(f["sheet"], f["cell"]) for f in json.load(open(f"{lt.P}/flags.json"))}
    pool = [m for m in man if m["id"] != "PLANT" and (m["sheet"], m["cell"]) not in flags]
    pick = random.Random(seed).sample(pool, n)
    with ThreadPoolExecutor(5) as ex:
        ok = list(ex.map(big, [(m["id"], m["leaf"]) for m in pick]))
    pick = [m for m, o in zip(pick, ok) if o]
    os.makedirs(f"{RC}/sheets", exist_ok=True)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
    key = []
    for s in range(0, len(pick), 2):
        sheet = Image.new("RGB", (2000, 1500), "white")
        d = ImageDraw.Draw(sheet)
        for k, m in enumerate(pick[s:s + 2]):
            im = Image.open(f"{BIG}/{m['id']}/{m['leaf']:04d}.jpg").convert("RGB")
            im.thumbnail((992, 1492))
            x = k * 1000 + 4
            sheet.paste(im, (x, 4))
            d.rectangle([x, 4, x + 60, 56], fill="yellow")
            d.text((x + 16, 6), "LR"[k], fill="black", font=font)
            key.append(dict(sheet=s // 2, side="LR"[k], id=m["id"], leaf=m["leaf"]))
        sheet.save(f"{RC}/sheets/r{s // 2:04d}.jpg", quality=85)
    json.dump(key, open(f"{RC}/key.json", "w"))
    print(len(pool), "unflagged pages;", len(pick), "sampled on", (len(pick) + 1) // 2, "sheets")


if __name__ == "__main__":
    {"flagged": flagged, "recall": recall}[sys.argv[1]]()
