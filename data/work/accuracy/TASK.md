# Independent re-reading of sampled word-list entries (accuracy check)

For each source key assigned to you:
- data/work/accuracy/sources.json has its Internet Archive id (`ia`), the leaves holding the list, and source_url.
- data/work/accuracy/<key>.sample.csv lists sampled rows: row, section_heading, gloss_as_printed, language_label,
  and an empty form_read column.

Your job: find each sampled gloss on the page images and write the non-European form exactly as printed
(spelling, accents, punctuation, hyphens) into form_read. Where the table has several language columns,
language_label says which column. If you cannot find or read an entry, write "?" and nothing else.

RULES
- Read from page IMAGES. Do NOT open data/work/extract3/ (the existing transcriptions) or any *_djvu.txt OCR:
  this is an independent second reading and peeking makes it worthless.
- Images: https://iiif.archive.org/iiif/<ia>$<leaf>/full/full/0/default.jpg (or .../full/1400,/0/default.jpg;
  if that fails try https://archive.org/download/<ia>/page/n<leaf>.jpg). Save under your scratch folder
  and read them with the Read tool; crop/enlarge regions with Python PIL when print is small (do this for
  accents). For steere_formosa1874 leaves 24–33 the table is printed sideways: rotate the image first.
  For dudley_arcano the image is data/work/extract3/dudley_img/159.jpg (manuscript; Italian glosses).
- Write data/work/accuracy/<key>.read.csv with columns row,form_read (one line per sampled row). Use Python's
  csv module, utf-8.
Scratch folder: /private/tmp/claude-504/s/722003524735/scratchpad/acc/<key>/ . Python: .venv/bin/python
(working dir /Users/benbreen/Code/HistoricalVocab).
Return: per key, how many rows read and how many "?", plus anything odd about the pages.
