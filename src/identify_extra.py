"""Language identification for tables added after the first 19 (same method as build_site_data.py).

For every table in the site catalogue that has no identification, compare its printed forms against the
ASJP and Lexibank wordlists (identify2.identify). Glosses in other languages use the English renderings in
data/site/gloss_en/<id>.json when present. Output: data/site/ident_extra.json  {table id: identification}.

Usage: python src/identify_extra.py [table ids...]   (default: all tables without one)
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import build_site_v2 as B  # noqa: E402
import identify2 as I  # noqa: E402

OUT = "data/site/ident_extra.json"
PROFILE = {"caddo": "french"}  # spelling convention of the recorder, where not English


def rows_for(tid, c):
    rows = list(csv.DictReader(open(c["csv"] + ".entries.csv", encoding="utf-8")))
    if c.get("filt"):
        rows = [r for r in rows if c["filt"] in (r.get("form_language_label_as_printed") or "").lower()]
    en = {}
    if os.path.exists(f"data/site/gloss_en/{tid}.json"):
        en = json.load(open(f"data/site/gloss_en/{tid}.json", encoding="utf-8"))
    return [(en.get(r["gloss_as_printed"], r["gloss_as_printed"]).rstrip(" ?"), r["form_as_printed"]) for r in rows
            if (r.get("form_as_printed") or "").strip()]


def main(ids):
    done = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    todo = [t for t, c in B.T.items() if c.get("kind") != "manuscript" and not c.get("ident") and (not ids or t in ids)]
    ref = I.Reference()
    for tid in todo:
        c = B.T[tid]
        ents = rows_for(tid, c)
        res = I.identify(ents, ref, set(), PROFILE.get(tid, "english"))
        done[tid] = res
        lead = res.get("leading") or {}
        print(f"{tid:26} {res['status']:9} concepts={res['n_concepts']:3}  "
              f"{' > '.join(h[0] for h in res['hierarchy'][-2:]) if res['hierarchy'] else ''}"
              f"  lead={lead.get('name')} z={lead.get('z')}", flush=True)
        json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
