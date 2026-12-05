"""Export the catalogue as a CLDF Wordlist (cldf/).

One CLDF language per table (a doculect: one language in one source), one form per entry, one parameter
per distinct gloss (linked to Concepticon where the gloss maps to a basic concept), one source per table.
Reads site/src/data/tables/*.json, so it reflects exactly what the site shows.
"""
import csv
import glob
import json
import os
import re
import unicodedata

OUT = "cldf"
SITE = "https://wordes-of-their-language.vercel.app"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "x"


def bibesc(s):
    return (s or "").replace("{", "(").replace("}", ")").replace("&", r"\&")


def main():
    os.makedirs(OUT, exist_ok=True)
    conc = {r["Concepticon_Gloss"]: r["Concepticon_ID"] for r in csv.DictReader(
        open("data/raw/lexibank_repo/cldf/concepts.csv", encoding="utf-8")) if r.get("Concepticon_Gloss")}
    tables = sorted((json.load(open(f, encoding="utf-8")) for f in glob.glob("site/src/data/tables/*.json")),
                    key=lambda t: t["wtl"])
    langs, forms, params, bib = [], [], {}, []
    for t in tables:
        key = slug(t["wtl"])
        ms = t["book"].get("kind") == "manuscript"
        langs.append(dict(ID=t["id"], Name=t["language"]["name"], Glottocode=t["language"]["glottocode"] or "",
                          Family=t["language"]["family"] or "", WTL_ID=t["wtl"],
                          Name_In_Source="; ".join(t["language"]["labels"]), Collector=t["provenance"]["collector"],
                          Place=t["provenance"]["place"], Date_Heard=t["provenance"]["heard"],
                          Date_Of_Source=t["book"]["printed"], Source_Kind="manuscript" if ms else "print"))
        fields = dict(author=t["book"]["author"], year=str(t["book"]["printed"]), title=t["book"]["title"] or t["book"]["short"],
                      howpublished=t["book"]["imprint"] or "", url=t["scan"]["url"],
                      note="; ".join(x for x in (t["scan"]["holder"], t["scan"]["note"], t.get("about")) if x))
        bib.append("@misc{%s,\n%s\n}\n" % (key, ",\n".join(f"  {k} = {{{bibesc(v)}}}" for k, v in fields.items() if v)))
        for e in t["entries"]:
            en = e.get("trans") if (e.get("trans") and not e.get("text")) else None
            gloss = (en or e.get("gloss") or "").strip()
            cs = e.get("concepts") or []
            pid = slug(cs[0]) if cs else "g-" + slug(gloss)
            p = params.setdefault(pid, dict(ID=pid, Name=cs[0].lower() if cs else gloss,
                                            Concepticon_ID=conc.get(cs[0], "") if cs else "",
                                            Concepticon_Gloss=cs[0] if cs else ""))
            page = None
            if e.get("box"):
                page = t["pages"][e["box"]["page"]]
            elif e.get("p") is not None:
                page = t["pages"][e["p"]]
            page_url = ""
            if page:
                page_url = page.get("href") or (f"https://archive.org/details/{t['scan']['ia']}/page/n{page['leaf']}" if t["scan"]["ia"] else "")
            note = (e.get("note") or {}).get("text") or ""
            forms.append(dict(ID=f"{t['id']}-{e['n']}", Language_ID=t["id"], Parameter_ID=pid, Value=e["form"],
                              Form=re.sub(r"[\s.,;:]+$", "", e["form"]) or e["form"], Gloss_In_Source=e.get("gloss") or "",
                              Text_In_Source=e.get("text") or "", Comment=note, Source=key, Page_URL=page_url,
                              Entry_URL=f"{SITE}/t/{t['id']}#{e['n']}"))

    def write(name, rows):
        with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    write("languages.csv", langs)
    write("parameters.csv", sorted(params.values(), key=lambda p: p["ID"]))
    write("forms.csv", forms)
    open(f"{OUT}/sources.bib", "w", encoding="utf-8").write("\n".join(bib))
    col = lambda name, prop=None, **kw: dict(name=name, **({"propertyUrl": f"http://cldf.clld.org/v1.0/terms.rdf#{prop}"} if prop else {}), **kw)
    meta = {
        "@context": ["http://www.w3.org/ns/csvw", {"@language": "en"}],
        "dc:conformsTo": "http://cldf.clld.org/v1.0/terms.rdf#Wordlist",
        "dc:title": "Wordes of their Language: early word lists of the world's languages",
        "dc:description": "Transcriptions of historical word lists (print and manuscript), one doculect per language per source, with links to page images.",
        "dc:source": "sources.bib",
        "tables": [
            {"url": "forms.csv", "dc:conformsTo": "http://cldf.clld.org/v1.0/terms.rdf#FormTable",
             "tableSchema": {"primaryKey": ["ID"], "columns": [
                 col("ID", "id"), col("Language_ID", "languageReference"), col("Parameter_ID", "parameterReference"),
                 col("Value", "value"), col("Form", "form"), col("Gloss_In_Source"), col("Text_In_Source"),
                 col("Comment", "comment"), col("Source", "source", separator=";"), col("Page_URL"), col("Entry_URL")],
                 "foreignKeys": [
                     {"columnReference": ["Language_ID"], "reference": {"resource": "languages.csv", "columnReference": ["ID"]}},
                     {"columnReference": ["Parameter_ID"], "reference": {"resource": "parameters.csv", "columnReference": ["ID"]}}]}},
            {"url": "languages.csv", "dc:conformsTo": "http://cldf.clld.org/v1.0/terms.rdf#LanguageTable",
             "tableSchema": {"primaryKey": ["ID"], "columns": [
                 col("ID", "id"), col("Name", "name"), col("Glottocode", "glottocode"), col("Family"), col("WTL_ID"),
                 col("Name_In_Source"), col("Collector"), col("Place"), col("Date_Heard"), col("Date_Of_Source"),
                 col("Source_Kind")]}},
            {"url": "parameters.csv", "dc:conformsTo": "http://cldf.clld.org/v1.0/terms.rdf#ParameterTable",
             "tableSchema": {"primaryKey": ["ID"], "columns": [
                 col("ID", "id"), col("Name", "name"), col("Concepticon_ID", "concepticonReference"), col("Concepticon_Gloss")]}},
        ],
    }
    json.dump(meta, open(f"{OUT}/Wordlist-metadata.json", "w"), indent=1)
    print(len(langs), "doculects,", len(forms), "forms,", len(params), "parameters,",
          sum(1 for p in params.values() if p["Concepticon_ID"]), "linked to Concepticon")


if __name__ == "__main__":
    main()
