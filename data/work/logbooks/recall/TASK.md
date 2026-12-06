# Reading logbook pages for language material

Folder data/work/logbooks/recall/sheets/ holds sheets r0000.jpg ... r0149.jpg. Each sheet shows two
manuscript pages side by side, marked L and R, from 19th-century ships' logbooks and journals. The
handwriting is legible at this size.

For every sheet in your range, open the sheet (Read tool) and look at both pages. Report any page that holds:
  W = a word list or vocabulary of a language other than English (words or phrases with translations,
      numerals with their names, even three or four pairs within a prose entry)
  T = running text in a language other than English (a sentence or more)
  N = scattered non-English words inside English prose (place names and ship names do not count)
Most pages are ordinary English log entries, tables, accounts or blank; report nothing for those.
Judge from the image only. Look at every sheet yourself, one at a time; do not skip or estimate.

Do not open any other file under data/work/logbooks/.
Write data/work/logbooks/recall/read_<N>.json: a list of {"sheet": <int>, "side": "L"|"R", "kind": "W"|"T"|"N",
"what": "<what is on the page, with a few words quoted as written>"}, and as the last element
{"sheets_viewed": [..]}. Return counts only.
