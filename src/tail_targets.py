"""Glottolog-tail targets: thinly documented languages, ranked for archival search, with their known sources.

A language is a target if Glottolog's most extensive description (MED) is a wordlist or less. For each target
we record its endangerment, its earliest dated documentation (from Glottolog's MED-over-time chain and its
linked references), and every reference Glottolog links to it. The reference list is the first layer of the
novelty check: a candidate source already on it, or already in Lexibank/ASJP, is not new.

Leverage is set before any search: thinner and later-documented languages in areas of early European contact
rank higher, because one early wordlist there is a large share of everything known.

Output: data/work/tail/targets.csv, data/work/tail/known_refs.jsonl
"""
import csv
import collections
import json
import os
import re
import zipfile

B = "data/raw/glottolog_cldf/cldf/"
OUT = "data/work/tail/"
REGIONS = {"Australia", "North America", "South America", "Africa", "Papunesia"}
AESN = {1: "not endangered", 2: "threatened", 3: "shifting", 4: "moribund", 5: "nearly extinct", 6: "extinct"}

med, aes, refs, chain = {}, {}, {}, {}
for r in csv.DictReader(open(B + "values.csv", encoding="utf-8")):
    p, g = r["Parameter_ID"], r["Language_ID"]
    if p == "med":
        med[g] = int(r["Value"])
    elif p == "aes":
        aes[g] = int(r["Value"])
    elif p == "bib":
        refs[g] = sorted(set((r["Source"] or "").split(";")) - {""})
    elif p == "medovertime":
        # Source looks like 300573[1989];2825[1883]
        chain[g] = [(k, int(y)) for k, y in re.findall(r"(\d+)\[(\d{4})", r["Source"] or "")]

langs = [r for r in csv.DictReader(open(B + "languages.csv", encoding="utf-8"))
         if r["Level"] == "language" and med.get(r["ID"]) == 4 and r["Macroarea"] in REGIONS]
wanted = {k for r in langs for k in refs.get(r["ID"], [])}

# Pull author/year/title (and notes that often name older sources) for every linked reference.
bib = {}
text = zipfile.ZipFile(B + "sources.bib.zip").read("sources.bib").decode("utf-8", "replace")
for m in re.finditer(r"@\w+\{(\d+),(.*?)\n\}", text, re.S):
    key = m.group(1)
    if key not in wanted:
        continue
    body = m.group(2)
    field = lambda f: (re.search(r"\b" + f + r"\s*=\s*\{(.*?)\},?\n", body, re.S) or [None, ""])[1].replace("\n", " ")
    bib[key] = dict(id=key, author=field("author"), year=field("year"), title=field("title"),
                    note=(field("ozbibnote") or field("note"))[:300])

def year(k):
    y = re.search(r"\d{4}", bib.get(k, {}).get("year", ""))
    return int(y.group()) if y else None

rows, known = [], []
for r in langs:
    g = r["ID"]
    years = [y for _, y in chain.get(g, [])] + [y for y in map(year, refs.get(g, [])) if y]
    earliest = min(years) if years else None
    n = len(refs.get(g, []))
    a = aes.get(g, 0)
    # Leverage prior: fewer references, later first record, higher endangerment.
    score = (3 if n <= 3 else 2 if n <= 8 else 1) + (2 if a >= 5 else 1 if a == 4 else 0) \
        + (2 if earliest and earliest >= 1880 else 1 if earliest and earliest >= 1820 else 0)
    rows.append(dict(glottocode=g, name=r["Name"], macroarea=r["Macroarea"], countries=r["Countries"],
                     aes=AESN.get(a, ""), n_refs=n, earliest_doc=earliest or "", score=score,
                     family=r["Family_ID"], lat=r["Latitude"], lon=r["Longitude"]))
    known.append(dict(glottocode=g, name=r["Name"], refs=[bib.get(k, {"id": k}) for k in refs.get(g, [])]))

rows.sort(key=lambda x: (-x["score"], x["n_refs"], x["name"]))
os.makedirs(OUT, exist_ok=True)
with open(OUT + "targets.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
with open(OUT + "known_refs.jsonl", "w", encoding="utf-8") as f:
    for k in known:
        f.write(json.dumps(k, ensure_ascii=False) + "\n")

print(len(rows), "targets")
print(collections.Counter(r["macroarea"] for r in rows))
print(collections.Counter(r["score"] for r in rows))
