"""Is each source on the site among Glottolog's references?

For every table: look for the source (author surname + year, or distinctive title words) (a) among the
references Glottolog links to that language, (b) among references linked to its relatives (same family
path), and (c) anywhere in Glottolog's bibliography. Output: data/work/glottolog_check.csv
"""
import csv
import glob
import json
import re
import sys
import unicodedata
import zipfile

sys.path.insert(0, "src")
from glotto_refs import _load  # noqa: E402

B = "data/raw/glottolog_cldf/cldf/"
STOP = set("the of and on in a an to with from for some its their language languages vocabulary words notes "
           "account description visit memoir journal language. de la du des le les van het der den von und".split())


def fold(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if c.isalnum() or c == " ")


def bib():
    z = zipfile.ZipFile(B + "sources.bib.zip")
    text = z.read(z.namelist()[0]).decode("utf-8", "replace")
    out = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", text, re.S):
        f = dict(re.findall(r"^\s{4}(\w+) = \{(.*)\},?$", m.group(2), re.M))
        out[m.group(1)] = dict(key=m.group(1), author=f.get("author", "") + " " + f.get("editor", ""), year=f.get("year", ""),
                               title=f.get("title", "") + " " + f.get("booktitle", "") + " " + f.get("journal", ""),
                               lgcode=f.get("lgcode", ""))
    return out


def surnames(s):
    s = re.sub(r"\(.*?\)|, from .*|, trans.*|\bRev\.|\bDr\.|\bSir\b|\bMr\b", " ", s or "")
    names = []
    for part in re.split(r";| and |,|/", s):
        w = [x for x in fold(part).split() if len(x) > 2]
        if w:
            names.append(w[-1])
    return [n for n in names if n not in ("expedition", "voyage", "officer", "anonymous", "fleet", "sources", "copied")]


def match(e, names, years, tw):
    a, t = fold(e["author"]), set(fold(e["title"]).split())
    y = re.findall(r"\d{4}", e["year"])
    name_ok = any(n in a for n in names)
    year_ok = any(abs(int(x) - yy) <= 1 for x in y for yy in years)
    title_ok = len(tw & t) >= max(2, min(4, len(tw) - 1)) if tw else False
    if name_ok and year_ok:
        return "author+year"
    if title_ok and year_ok:
        return "title+year"
    if name_ok and title_ok:
        return "author+title"
    return ""


def main():
    names_by_g, _, links, _ = _load()
    entries = bib()
    fam = {r["ID"]: r["Family_ID"] for r in csv.DictReader(open(B + "languages.csv", encoding="utf-8"))}
    by_fam = {}
    for g, keys in links.items():
        by_fam.setdefault(fam.get(g) or g, set()).update(keys)
    rows = []
    for f in sorted(glob.glob("site/src/data/tables/*.json")):
        t = json.load(open(f, encoding="utf-8"))
        g = t["language"]["glottocode"] or ""
        names = sorted(set(surnames(t["book"]["author"]) + surnames(t["provenance"]["collector"])))
        years = {t["book"]["printed"]}
        years |= {int(x) for x in re.findall(r"\b(1[5-9]\d\d)\b", str(t["provenance"]["heard"]))}
        tw = {w for w in fold((t["book"]["title"] or "") + " " + t["book"]["short"]).split() if w not in STOP and len(w) > 3}
        def look(keys):
            hits = []
            for k in keys:
                e = entries.get(k)
                if e:
                    m = match(e, names, years, tw)
                    if m:
                        hits.append(f"{m}: {e['author'].strip()[:40]} ({e['year']}) {e['title'].strip()[:70]}")
            return hits
        lang_hits = look(links.get(g, [])) if g else []
        fam_hits = look(by_fam.get(fam.get(g) or g, set())) if g and not lang_hits else []
        any_hits = look(entries) if not lang_hits and not fam_hits else []
        any_hits = [h for h in any_hits if h.startswith(("author+year", "title+year"))][:4]
        status = "under this language" if lang_hits else "under a related language" if fam_hits else \
                 "elsewhere in Glottolog" if any_hits else "not found"
        rows.append(dict(wtl=t["wtl"], id=t["id"], language=t["language"]["name"], glottocode=g,
                         source=f"{t['book']['author']}, {t['book']['short']} ({t['book']['printed']})",
                         n_refs_for_language=len(links.get(g, [])), status=status,
                         evidence=" || ".join((lang_hits or fam_hits or any_hits)[:3])))
    with open("data/work/glottolog_check.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    import collections
    print(collections.Counter(r["status"] for r in rows))
    for r in rows:
        print(f"{r['wtl']:10} {r['language'][:26]:26} {r['status']:26} {r['evidence'][:110]}")


if __name__ == "__main__":
    main()
