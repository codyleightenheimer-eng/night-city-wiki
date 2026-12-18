# Gear catalog source

The pages in `content/Gear Catalog/` are generated from the tab-separated files in `data/`. Edit a TSV, then run from the repository root:

    python3 tools/gear-catalog/build_pages.py tools/gear-catalog/data "content/Gear Catalog"

Weapons come from Blackhand's Street Weapons (which merges the core book, Chromebooks and sourcebooks); cyberware, armor and gear from the core rulebook and Chromebooks 1 to 4. Entries are stat summaries with short paraphrased notes. Rows sourced from Interface Magazine are kept in the data but left off the site (not canon for this campaign).
