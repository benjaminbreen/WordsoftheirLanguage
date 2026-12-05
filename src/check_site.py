"""Build check: fail when a table in site/src/data/tables is incomplete or inconsistent.

Errors stop the build; warnings are printed. Run after build_site_v2.py.
"""
import collections
import csv
import glob
import json
import os
import sys

import build_site_v2 as B

errors, warns = [], []
tables = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob("site/src/data/tables/*.json"))]
ids = collections.Counter(t["wtl"] for t in tables)
for t in tables:
    tid, c = t["id"], B.T.get(t["id"], {})
    def err(m): errors.append(f"{tid}: {m}")
    def warn(m): warns.append(f"{tid}: {m}")
    if ids[t["wtl"]] > 1:
        err(f"duplicate id {t['wtl']}")
    for k, v in (("language", t["language"]["name"]), ("author", t["book"]["author"]),
                 ("collector", t["provenance"]["collector"]), ("place", t["provenance"]["place"]),
                 ("heard", t["provenance"]["heard"]), ("short title", t["book"]["short"])):
        if not str(v or "").strip():
            err(f"blank {k}")
    if len(str(t["provenance"]["heard"])) > 40:
        err("'heard' is a sentence, not a date")
    if not t["entries"]:
        err("no entries")
    if not t["pages"]:
        err("no page images")
    for p in t["pages"]:
        if not os.path.exists("site/public" + p["sm"]):
            err(f"missing image {p['sm']}")
    if not os.path.exists(f"site/public/covers/{t['book']['cover']}-360.webp"):
        err("missing cover")
    if c.get("csv") and not c.get("filt"):
        n = sum(1 for r in csv.DictReader(open(c["csv"] + ".entries.csv", encoding="utf-8")) if (r.get("form_as_printed") or "").strip())
        if n != len(t["entries"]):
            err(f"{len(t['entries'])} entries on the site, {n} in the transcription")
    if not t["language"]["glottocode"]:
        warn("no Glottolog code")
    if not t["identification"] and t["book"].get("kind") != "manuscript":
        warn("no language identification")
    loc = t["stats"]["located"] + sum(1 for e in t["entries"] if e.get("p") is not None and not e.get("box"))
    if loc < 0.6 * len(t["entries"]):
        warn(f"only {loc} of {len(t['entries'])} entries placed on a page")
print(f"{len(tables)} tables checked: {len(errors)} errors, {len(warns)} warnings")
for m in errors:
    print("ERROR  ", m)
for m in warns:
    print("warning", m)
sys.exit(1 if errors else 0)
