"""Split multi-language sources into one table per language (one table = one language in one source).

Reads the parent record in data/site/extra_tables.json and its transcription, writes a derived
transcription per language to data/work/extract3/split/<id>.entries.csv, and replaces the parent record
with the child records. Ids extend the parent's permanent id: WTL-0041 -> WTL-0041a, WTL-0041b, ...
Glottolog codes are given only where the identification is established; otherwise the name is as printed.
"""
import csv
import json
import os

REG = "data/site/extra_tables.json"
OUT = "data/work/extract3/split"

# parent id -> list of children: (suffix id, language name, glottocode, row test, overrides)
L = lambda *labels: (lambda r: r["form_language_label_as_printed"].strip().rstrip(".") in labels)
SPLITS = {
    "sino": [
        ("sino_popo", "“Popo and Jelakufi” (Gbe)", "", L("Popo and Jelakufi People"), {}),
        ("sino_hausa", "Hausa", "haus1257", L("Awŭsa People"), {}),
        ("sino_fon", "Fon", "fonn1241", L("Dahomi"), {}),
    ],
    "formosa": [
        ("formosa_tsuiwhan", "Thao (Tsui-whan)", "thao1240", L("Tsui-whan"), {"leaves": list(range(24, 36))}),
        ("formosa_lekwhan", "Lek-whan", "", L("Lek-whan"), {"leaves": list(range(24, 36))}),
        ("formosa_chewhan", "Che-whan", "", L("Che-whan"), {"leaves": list(range(24, 36))}),
        ("formosa_pepo_kongana", "Sirayaic (Pepo-whan of Kongana)", "sira1267",
         lambda r: r["form_language_label_as_printed"] == "Pepo-whan" and "Kongana" in r["note"],
         {"leaves": list(range(24, 34)), "about": "Fourth of Steere's six lists: words of the Pepo-whan of Kongana, a language he found remembered only by old women."}),
        ("formosa_pepo_baukimseng", "Sirayaic (Pepo-whan of Baukimseng)", "sira1267",
         lambda r: r["form_language_label_as_printed"] == "Pepo-whan" and "Kongana" not in r["note"],
         {"leaves": list(range(24, 36)), "about": "Fifth of Steere's six lists, with sentences: words of the Pepo-whan of Baukimseng (printed Bankimseng)."}),
        ("formosa_kalewhan", "Kale-whan", "", L("Kale-whan"), {"leaves": list(range(24, 34))}),
        ("formosa_onlau", "Onlau", "", L("Onlau"), {"leaves": [34, 35], "collector": "Rev. G. L. Mackay",
                                                    "about": "Words from the people living east of Onlau, furnished to Steere by the Rev. Mr Mackay."}),
        ("formosa_pilam", "Puyuma (Pilam)", "puyu1239", L("Pilam"), {"leaves": [34, 35], "collector": "Rev. H. Ritchie",
                                                                     "about": "Words of Pilam on the east coast, furnished to Steere by the Rev. Mr Ritchie."}),
    ],
    "kafir": [
        ("kafir_trumpp", "Kafir (Nuristani)", "", L("Kāfir"), {}),
        ("kafir_burnes", "Burnes's “Kafir” words", "", L("Burnes"),
         {"leaves": [23, 24, 25], "collector": "Sir Alexander Burnes",
          "about": "Words printed by Burnes as Kafir, set beside Trumpp's list; Trumpp held them to be a Kohistan dialect."}),
        ("kafir_kuhistani", "Kūhistānī (Kooner)", "", L("Kūhistānī (Kooner)"), {"leaves": [26]}),
    ],
    "brinton1892": [
        ("jebero", "Jebero", "jebe1250", L("Jivaro"), {"leaves": [21, 22, 23], "heard": "late 18th century",
         "about": "From two anonymous manuscripts in the British Museum, a Spanish–Quechua–Xebero vocabulary and a Xebero grammar, probably by a German Jesuit; printed by Brinton as “Jivaro”."}),
        ("cholon", "Cholón", "chol1284", L("Cholona"), {"leaves": [29, 30], "heard": "1748", "collector": "Pedro de la Mata",
         "about": "From Pedro de la Mata's Arte de la Lengua Cholona (Truxillo, 1748), in the copy made by Fr. Gerónimo Clota in 1772."}),
        ("manao", "Manao", "mana1299", L("Manao"), {"leaves": [33], "heard": "c. 1740",
         "about": "From a manuscript Doutrina christã in the language of the Manaos, apparently a copy of a work of 1740."}),
        ("bonari", "Bonari", "bona1255", L("Bonari"), {"leaves": [39], "heard": "before 1874",
         "about": "Taken by Souza from the last old woman of the tribe and printed in his Pará e Amazonas (1874–75); copied for Brinton by A. Ernst."}),
        ("hongote", "“Hongote”", "", L("Hongote"), {"leaves": [40, 41], "heard": "c. 1789",
         "about": "From British Museum Add. MS 17,631, a Spanish manuscript of about 1789, with its Spanish glosses."}),
    ],
    "matagalpa": [
        ("cacaopera", "Cacaopera", "caca1247", L(""), {"collector": "Jeremías Mendoza", "place": "Cacaopera, El Salvador", "heard": "1895",
         "about": "Words from Jeremías Mendoza's article on Cacaopera in La Universidad (San Salvador), June 1895."}),
        ("matagalpa", "Matagalpa", "mata1288", L("N"), {"collector": "Rev. Victor Noguera", "place": "Matagalpa, Nicaragua", "heard": "after 1853",
         "about": "Words marked N., from the list made by the Rev. Victor Noguera for C. H. Berendt."}),
    ],
    "orinoco": [
        ("yavitero", "Yavitero", "yavi1245", L("Yavitero"), {"leaves": [1, 2, 3, 4, 5]}),
        ("puinave", "Puinave", "puin1248", L("Puinave"), {"leaves": [4, 5, 6, 7]}),
        ("piaroa", "Piaroa", "piar1243", L("Piaroa"), {"leaves": [6, 7, 8, 9]}),
    ],
    "mosquito": [
        ("rama", "Rama", "rama1270", L("Rama"), {}),
        ("kuna_siebarger", "San Blas Kuna", "sanb1242", L("San Blas"), {}),
        ("twaka", "Tawahka (Twaka)", "maya1285", L("Twaka"), {}),
    ],
}


PARENT_CSV = {"sino": "crummell_sino1862", "formosa": "steere_formosa1874", "kafir": "trumpp_kafir1862",
              "brinton1892": "brinton1892_southamerica", "matagalpa": "matagalpa_brinton1895",
              "orinoco": "orinoco_montolieu", "mosquito": "mosquito_siebarger1891"}


def refresh():
    """Rewrite the per-language transcriptions from their sources (after a source file is corrected)."""
    for parent, kids in SPLITS.items():
        rows = list(csv.DictReader(open(f"data/work/extract3/{PARENT_CSV[parent]}.entries.csv", encoding="utf-8")))
        for kid, _, _, test, _ in kids:
            sub = [r for r in rows if test(r)]
            with open(f"{OUT}/{kid}.entries.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                for n, r in enumerate(sub, 1):
                    w.writerow(dict(r, n=n))


def main():
    os.makedirs(OUT, exist_ok=True)
    reg = json.load(open(REG, encoding="utf-8"))
    out = []
    for rec in reg:
        kids = SPLITS.get(rec["id"]) if not rec.get("parent") else None
        if not kids:
            out.append(rec)
            continue
        rows = list(csv.DictReader(open(rec["csv"] + ".entries.csv", encoding="utf-8")))
        used = 0
        for i, (kid, lang, glotto, test, over) in enumerate(kids):
            sub = [r for r in rows if test(r)]
            used += len(sub)
            path = f"{OUT}/{kid}"
            with open(path + ".entries.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                for n, r in enumerate(sub, 1):
                    w.writerow(dict(r, n=n))
            child = dict(rec, id=kid, wtl=rec["wtl"] + "abcdefghij"[i], csv=path, lang=lang, glotto=glotto,
                         parent=rec["id"], img=rec["id"], cover=rec.get("cover", rec["id"]))
            child.pop("cols", None)
            child.update(over)
            out.append(child)
            print(child["wtl"], kid, len(sub))
        assert used == len(rows), (rec["id"], used, len(rows))
    out.sort(key=lambda r: r["wtl"])
    json.dump(out, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import sys
    refresh() if "--refresh" in sys.argv else main()
