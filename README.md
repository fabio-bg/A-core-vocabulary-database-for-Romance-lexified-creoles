# A core vocabulary database for Romance lexified creoles
Welcome to this open-access comparative database containing over 6500 basic lexemes in 34 French, Portuguese and Spanish creole languages. It is designed to aid the documentation of often under-researched languages and provide a new tool for comparative linguistic research. Released at the 24th Annual Conference of the Association of Portuguese and Spanish-Lexified Creoles (ACBLPE) and the Summer Conference of the Society for Pidgin and Creole Linguistics (SPCL) - 2026, hosted by Aarhus University.

# Contents:
Besides the database file (Comparative database - Swadesh Lists.csv), we provide the supplementary materials for the thesis "A core vocabulary database for Romance lexified creoles (and what we can do with it)" (Granja 2026; https://studenttheses.uu.nl/items/75140c08-5e2d-4c44-b3af-2d7e3ff8e843). They are contained in the folders "Nexus files" and ".csv files".

# Website:
This database is now available as the website RomCreoleLex, temporarily hosted at: https://complete.huma-num.fr/RomCreoleLex/#home 

# Browsing the database locally:
The database is also available as a [CLDF](https://cldf.clld.org) Wordlist (folder `cldf/`), with a small web viewer in the style of the [CLLD](https://clld.org) apps (folder `web/`). The viewer has a map of the languages, a page for every language, concept and source, and a searchable table of all words.

**Open the viewer** (needs Python 3 and an internet connection for the map and fonts):

```bash
python3 -m http.server 8000 --directory web
```

Then open http://localhost:8000 in your browser.

**Rebuild after editing the CSV files.** The CLDF data and the viewer are generated from `Comparative database - Swadesh Lists.csv`, `Coordinates.csv` and `Bibliography.csv`:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
rm -rf cldf
.venv/bin/python scripts/build_cldf.py
.venv/bin/cldf validate cldf/Wordlist-metadata.json
.venv/bin/python scripts/export_web.py
```

Contents:
- `cldf/`: languages, concepts, forms and sources (BibTeX) as a CLDF Wordlist.
- `scripts/build_cldf.py`: converts the CSV files into CLDF. Lexifier and region groupings for each language are set at the top of this script.
- `scripts/export_web.py`: writes `web/data.json` from the CLDF data.
- `web/`: the viewer (`index.html`), its data and a world map outline (Natural Earth, via world-atlas).

# How to cite:
**The database:** Granja, Fábio Barcellos. 2026. A core vocabulary database for Romance lexified creoles (v. 1.0). https://doi.org/10.5281/zenodo.21010342

**The thesis:** Granja, Fábio Barcellos. 2026. A core vocabulary database for Romance lexified creoles (and what we can do with it) [Master's thesis, Utrecht University]. https://studenttheses.uu.nl/items/75140c08-5e2d-4c44-b3af-2d7e3ff8e843

# Latest updates:
17/12/2026. Website creation and temporary hosting address (https://complete.huma-num.fr/RomCreoleLex/#home)

01/12/2026. Added "Coordinates.csv" file, containing the locations where the sample languages are spoken; Added "Glottocodes.csv" file, containing the glottocodes for the sample languages

24/09/2026. Increased sample size for Réunionese (144 → 194), Guinea-Bissau Creole (195-198) and Santo Antão Cape Verdean (201 → 203)
