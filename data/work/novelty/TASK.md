# Novelty audit: is this historical word list already known and used in the literature on its language?

"Not in Glottolog's bibliography" does not mean unknown. For each source assigned to you, find out whether
scholars of that language already know and use THIS word list. Record evidence, not impressions.

The transcription of each list is at site/src/data/tables/<id>.json (fields: language, book, provenance,
about, entries[{n, form, gloss}]). Read it first.

Do all three checks for each source:
1. SPECIALIST SOURCE LISTS. Find the standard place where early sources for the language are listed
   (a reference grammar or dictionary's history-of-documentation section, a dedicated bibliography such as
   Pilling for North America, Ray 1907 for Torres Strait, source lists for Formosan languages, Doke/Cust for
   Africa, a Wikipedia or Glottolog-external survey, an Endangered Languages Project entry, AIATSIS, etc.)
   and check whether this source appears. Name the work you checked and what it says. If you could not see
   inside it, say so.
2. FORM SEARCH. Pick 3-5 distinctive forms from the list (long, unusual spellings, not numerals shared with
   other lists) and search for each in quotation marks (web search; Google Books and Internet Archive
   full-text search where possible, e.g. https://archive.org/advancedsearch.php is metadata only, so use
   web search with the quoted form plus the language name). A later author who used the list will
   reproduce its spellings. Report each form searched and what came up (ignore hits that are the source
   itself or this project's own site).
3. CITATIONS. Search for the author + title/journal + language name to find later works citing the source
   for its linguistic content.

Verdicts:
  known        = a specialist work lists or uses this list (give the reference and how you know)
  mentioned    = the source is cited in the literature, but you found no sign anyone used the word list
  not_found    = none of the three checks found any use or mention in the literature on the language
  unclear      = evidence conflicts or could not be obtained (say what is missing)
Be strict: "not_found" must list everything you searched. Do not claim a work says something you did not
see; say "from memory" where that is the basis. Never bypass bot checks.

Write data/work/novelty/<id>.json:
{ "id", "language", "source", "verdict", "check1": {"works_checked": [...], "finding": "..."},
  "check2": [{"form": "...", "query": "...", "result": "..."}], "check3": "...",
  "earliest_other_record": "the earliest OTHER known record of this language you found, with date",
  "who_to_ask": "a named specialist or institution who could settle it, if verdict is not 'known'",
  "urls": ["only URLs you actually opened"], "summary": "two plain sentences" }
Return a short report: one line per source with the verdict and the decisive evidence.
