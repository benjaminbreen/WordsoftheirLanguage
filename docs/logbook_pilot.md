# Pilot: finding word lists in untranscribed manuscript page images (2026-12-05)

Corpus: whaling and trading logbooks and journals on the Internet Archive (New Bedford Whaling Museum,
Providence Public Library Nicholson collection, Nantucket Historical Association): 3,666 items, at least
426,000 pages (`data/work/logbooks/items.json`). Catalogue descriptions mention language material in 11.

Method (`src/logbook_triage.py`): 400-pixel page thumbnails laid out twelve to a contact sheet; readers
judge by layout only and flag cells that may hold a word list (A) or are list-like and worth a look (B).

Sample: 10 logbooks drawn at random (1,866 pages), the 2 logbooks whose catalogue entries mention
language material (390 pages), and 7 planted manuscript pages known to hold word lists. 2,263 pages on
189 sheets, read by 5 agents.

Results
- Flags: 30 of 2,263 pages (11 A, 19 B).
- Planted pages: 6 of 7 found. The miss is a glossary page with paragraph-length entries, which looks like
  prose at thumbnail size. The planted pages are on different paper from the logbooks, so this is an easy test.
- Catalogue-flagged logbooks: both found without being told.
  - ms220log212 (Nantucket MS220 Log 212, Rob Roy / Mentor, north-west coast trade, 1820s): leaves 68-72
    flagged A. Leaf 68 is headed "Kygarnee Language"; leaves 69-72 are a four-column comparative table,
    "Kigarnee, Skitegates, Cumshewas &c" | "Chatham Straits, Stickeen, Henegar &c" | English | "Newettee".
  - KWM-72: 11 pages of non-English running text flagged B.
- The 10 random logbooks: 4 B flags in 1,866 pages, no A.
- Effort: about 185,000 tokens per agent for 38 sheets (roughly 400 tokens per page), 90 seconds each.

Open: reading of the B flags; transcription and novelty audit of the Kygarnee vocabulary; recall on
unflagged pages (a random sample of unflagged pages has not been read).
