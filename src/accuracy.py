"""Compare an independent second reading of sampled entries with the transcription.

Inputs: data/work/extract3/<key>.entries.csv and data/work/accuracy/<key>.read.csv (row, form_read).
Three levels: exact; ignoring trailing punctuation, case and bracketed tags; and also ignoring accents.
Output: data/work/accuracy/report.csv and disagreements.csv (for checking against the page).
"""
import csv
import glob
import os
import re
import unicodedata


def loose(s):
    s = unicodedata.normalize("NFC", (s or "").replace("\u0307", ""))  # same accents, however encoded
    s = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", s)
    s = s.replace("ſ", "s").replace("ᶜ", "").replace("ʿ", "").replace("’", "'").replace("′", "'")
    return re.sub(r"[\s.,;:!?*\-—'\"“”]+", "", s).lower()


def bare(s):
    return "".join(c for c in unicodedata.normalize("NFKD", loose(s)) if not unicodedata.combining(c))


def main():
    rep, dis = [], []
    for f in sorted(glob.glob("data/work/accuracy/*.read.csv")):
        key = os.path.basename(f)[:-9]
        rows = [r for r in csv.DictReader(open(f"data/work/extract3/{key}.entries.csv", encoding="utf-8"))
                if r["form_as_printed"].strip()]
        n = ex = lo = ba = unread = 0
        for r in csv.DictReader(open(f, encoding="utf-8")):
            a = rows[int(r["row"]) - 1]["form_as_printed"].strip()
            b = (r["form_read"] or "").strip()
            if b in ("?", ""):
                unread += 1
                continue
            alts = [x.strip() for x in b.split("||")]  # either reading may match (two same-named columns)
            n += 1
            e = any(a == x for x in alts)
            l = any(loose(a) == loose(x) or loose(x) and loose(a).startswith(loose(x)) for x in alts)
            d = any(bare(a) == bare(x) or bare(x) and bare(a).startswith(bare(x)) for x in alts)
            ex += e
            lo += l
            ba += d
            if not l:
                dis.append(dict(key=key, row=r["row"], gloss=rows[int(r["row"]) - 1]["gloss_as_printed"],
                                transcription=a, second_reading=b, differs="letters" if not d else "accents only"))
        rep.append(dict(key=key, sampled=n, unread=unread, exact=ex, same_letters_and_accents=lo, same_letters=ba,
                        letter_agreement=round(ba / n, 3) if n else ""))
    for name, data in (("report", rep), ("disagreements", dis)):
        with open(f"data/work/accuracy/{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    for r in rep:
        print(f"{r['key']:28} n={r['sampled']:3} exact={r['exact']:3} +accents={r['same_letters_and_accents']:3} letters={r['same_letters']:3}  {r['letter_agreement']}")


if __name__ == "__main__":
    main()
