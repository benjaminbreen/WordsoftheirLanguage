# Visual triage of manuscript page thumbnails

Folder data/work/logbooks/round2/sheets/ holds contact sheets s0000.jpg ... Each sheet shows 12 page
thumbnails in a 4x3 grid; each cell has a yellow number (1-12). The pages come from 19th-century ships'
logbooks and journals and a few other manuscripts. Most pages are daily log entries in prose, weather and
position tables, accounts, crew lists, sketches, or blank.

Your job: for every sheet in your range, look at the sheet (Read tool) and report cells that may hold a
WORD LIST or VOCABULARY of a language other than English: typically two (or more) columns of short items
paired line by line (word = word), a list of numerals with words beside them, short phrases with
translations, or a page headed with something like "words", "language", "vocabulary", a people's or
island's name. You cannot read the handwriting at this size; judge by layout and any legible headings.

Grades:
  A = looks like a word list / vocabulary (paired short items in columns, not numbers)
  B = list-like and not obviously a log table, accounts, or crew list; worth a closer look
Do not flag ordinary log pages (dated prose entries; ruled tables of hours, courses, winds, latitude),
accounts with money columns, or blank pages. When unsure between B and nothing, give B.

Do not open any other file in data/work/logbooks/ (in particular not manifest.json).
Write data/work/logbooks/round2/triage_<N>.json: a list of {"sheet": <int>, "cell": <int>, "grade": "A"|"B",
"why": "<a few words>"} and also {"sheets_viewed": [..]} as the last element. Return counts only.
