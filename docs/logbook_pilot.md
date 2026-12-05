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

Reading the flags (`data/work/logbooks/pilot/flags_read.json`)
- 23 flagged logbook pages were read at full size (the other 7 flags are the planted pages). 5 hold word
  lists (all in ms220log212); 12 hold other non-English writing (KWM-72, Hawaiian verse and letter text);
  the rest are accounts, crew lists and tables of positions.
- The random logbooks produced no word lists.

The Rob Roy vocabulary
- Leaves 68-72 transcribed (`src/kygarnee_ms.py`; 436 rows) and published as three tables: Haida as used in
  trade (WTL-0060a, 253 entries), Tlingit (WTL-0060b, 105), "Newettee" (WTL-0060c, 77).
- Identification against modern word lists: the first column matches Northern Haida, the second Tlingit.
  The Newettee column gives no usable match; it mixes Wakashan numerals with trade-jargon words.
- Novelty audit (`data/work/novelty/kygarnee.json`): verdict "mentioned". A note in Archaeologia Americana 2
  (1836) describes a manuscript journal of Capt. William Bryant, 1820-7, with vocabularies of several
  dialects, including one "which he terms Newettee or Nooitty". Gallatin credits his Queen Charlotte's
  Island list to "Sturgis; Bryant", but the printed words are not in this manuscript's spellings. No
  printing of these columns was found, and no use of them by linguists. Historians cite the journal
  (Gibson 1992; Galois 2003; Kan 2015, which credits Malloy 2006 with naming Bryant as the keeper).
  Not established: whether Log 212 is the journal the 1836 committee held (the dates differ). Not seen:
  Malloy, Howay, Enrico's Haida dictionary, Lillard & Glavin.

Open: recall on unflagged pages (a random sample of unflagged pages has not been read). Running the triage
over the whole corpus needs an API key; at about 400 tokens per page the 426,000 pages come to roughly
170 million input tokens.
