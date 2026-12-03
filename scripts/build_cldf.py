"""Build the CLDF Wordlist in cldf/ from the CSV files at the root of this repository.

Run from anywhere:  python scripts/build_cldf.py
"""
import csv, re, unicodedata, pathlib, json
from pycldf import Wordlist, Source

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT
OUT = ROOT / "cldf"

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "", s)

def idslug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")

def dms(part):
    """Parse '18°32′9″N' or '17.070°N' or 10°06'12.3"N into decimal degrees."""
    part = part.strip()
    hemi = part[-1]
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", part[:-1])]
    val = sum(n / 60 ** i for i, n in enumerate(nums))
    return round(-val if hemi in "SW" else val, 5)

# --- language metadata -----------------------------------------------------
LEX = {}
for n in ["Korlai", "Daman", "Diu", "Sri Lanka PT", "Kannur", "Malacca", "Macau", "Tugu/Batavia",
          "Santiago CV", "Santo Antão CV", "São Vicente CV", "Fogo CV", "Brava CV",
          "Santome", "Fá d'Ambô", "Principense", "Angolar", "Guinea Bissau", "Casamancese"]:
    LEX[n] = "Portuguese"
LEX["Papiamentu"] = "Portuguese/Spanish"
for n in ["Palenquero", "Cavite Chabacano", "Ternate Chabacano", "Zamboanga Chabacano"]:
    LEX[n] = "Spanish"
for n in ["Karipuna", "Louisiana", "Guianese", "Haitian", "Mauritian", "Guadeloupean",
          "Martinican", "Saint Lucian", "Réunionese", "Seychellois"]:
    LEX[n] = "French"
REGION = {
    **{n: "South Asia" for n in ["Korlai", "Daman", "Diu", "Sri Lanka PT", "Kannur"]},
    **{n: "Southeast & East Asia" for n in ["Malacca", "Macau", "Tugu/Batavia"]},
    **{n: "Upper Guinea" for n in ["Santiago CV", "Santo Antão CV", "São Vicente CV", "Fogo CV",
                                     "Brava CV", "Guinea Bissau", "Casamancese"]},
    **{n: "Gulf of Guinea" for n in ["Santome", "Fá d'Ambô", "Principense", "Angolar"]},
    **{n: "Philippines" for n in ["Cavite Chabacano", "Ternate Chabacano", "Zamboanga Chabacano"]},
    **{n: "Caribbean & Americas" for n in ["Papiamentu", "Palenquero", "Karipuna", "Louisiana", "Guianese",
                                            "Haitian", "Guadeloupean", "Martinican", "Saint Lucian"]},
    **{n: "Indian Ocean" for n in ["Mauritian", "Réunionese", "Seychellois"]},
}
HEADER_ALIAS = {"Macao": "Macau", "Papiamento": "Papiamentu"}

coords = {}
for r in csv.DictReader(open(SRC / "Coordinates.csv", encoding="utf-8")):
    lat, lon = re.split(r"(?<=[NS])\s+", r["Coordinates"].strip())
    coords[r["Language"].strip()] = (dms(lat), dms(lon))

# --- sources ---------------------------------------------------------------
sources, src_label, src_citation, src_langs = [], {}, {}, {}
for r in csv.DictReader(open(SRC / "Bibliography.csv", encoding="utf-8")):
    label = r["Author"].strip()
    sid = slug(label)
    citation = re.sub(r"\s+", " ", r["Source"]).strip()
    if r["Bibtex"].strip():
        bib = re.sub(r"^(\s*@\w+\{)[^,]+,", lambda m: m.group(1) + sid + ",", r["Bibtex"].strip(), count=1)
        src = Source.from_bibtex(bib, lowercase=True)
    else:
        # No BibTeX given: keep the plain citation, and pull author/year/title out of it where it has
        # the usual "Author. Year. Title." shape.
        m = re.match(r"^(.+?)\.\s*(\d{4})\.\s*(.+?)\.(?:\s|$)", citation)
        fields = dict(author=m.group(1), year=m.group(2), title=m.group(3)) if m else dict(title=citation)
        src = Source("misc", sid, **fields)
    src["citation"] = citation
    src["label"] = label
    sources.append(src)
    src_label[re.sub(r"\s", "", label)] = sid
MISSING_REFS = []

# --- forms -----------------------------------------------------------------
rows = list(csv.reader(open(SRC / "Comparative database - Swadesh Lists.csv", encoding="utf-8")))
header = rows[0]
body = [r for r in rows[1:] if r[0].strip() and r[0].strip() != "Total"]

glottocodes = {r["Language"].strip(): r["Glottocode"].strip() or None
               for r in csv.DictReader(open(SRC / "Glottocodes.csv", encoding="utf-8"))}
glottocodes.update({"Portuguese": "port1283", "Spanish": "stan1288", "French": "stan1290"})

languages = []
for name in ["Portuguese", "Spanish", "French"]:
    languages.append(dict(ID=idslug(name), Name=name, Latitude=None, Longitude=None,
                          Glottocode=glottocodes[name],
                          Lexifier=name, Region="Lexifier", Is_Lexifier=True))
lang_cols = []
for i in range(5, len(header), 2):
    name = HEADER_ALIAS.get(header[i].strip(), header[i].strip())
    lat, lon = coords[name]
    lid = idslug(name)
    languages.append(dict(ID=lid, Name=name, Latitude=lat, Longitude=lon,
                          Glottocode=glottocodes[name], Lexifier=LEX[name], Region=REGION[name], Is_Lexifier=False))
    lang_cols.append((i, lid))
lex_cols = [(2, "portuguese"), (3, "spanish"), (4, "french")]

parameters, forms = [], []
for r in body:
    gloss = r[0].strip()
    pid = idslug(gloss)
    parameters.append(dict(ID=pid, Name=gloss, Semantic_Class=r[1].strip() or None))
    for i, lid in lex_cols + lang_cols:
        value = r[i].strip()
        if not value:
            continue
        srcs = []
        if i >= 5:
            key = re.sub(r"\s", "", r[i + 1])
            if key:
                if key not in src_label:
                    sid = slug(key)
                    src_label[key] = sid
                    MISSING_REFS.append(key)
                    s = Source("misc", sid, title="[Reference not in bibliography]")
                    s["label"] = r[i + 1].strip()
                    s["citation"] = r[i + 1].strip() + " [full reference missing from Bibliography.csv]"
                    sources.append(s)
                srcs = [src_label[key]]
                src_langs.setdefault(src_label[key], set()).add(lid)
        comment = None
        m = re.search(r"\(([^)]*)\)", value)
        if m:
            comment = m.group(1)
        clean = re.sub(r"\s*\([^)]*\)", "", value).strip()
        parts = [p.strip() for p in re.split(r"\s*[,/]\s*", clean) if p.strip()]
        for k, p in enumerate(parts, 1):
            forms.append(dict(
                ID=f"{lid}-{pid}" + (f"-{k}" if len(parts) > 1 else ""),
                Language_ID=lid, Parameter_ID=pid, Value=value, Form=p,
                Comment=comment, Source=srcs))

for s in sources:
    if s.id in src_langs:
        s["languages"] = ", ".join(sorted(src_langs[s.id]))

# --- write CLDF -------------------------------------------------------------
ds = Wordlist.in_dir(OUT)
ds.add_component("LanguageTable", "Lexifier", "Region",
                 {"name": "Is_Lexifier", "datatype": "boolean"})
ds.add_component("ParameterTable", "Semantic_Class")
ds.add_columns("FormTable", {"name": "Value", "propertyUrl": "http://cldf.clld.org/v1.0/terms.rdf#value"})
ds.properties.update({
    "dc:title": "A core vocabulary database for Romance lexified creoles",
    "dc:description": ("Open-access comparative database containing over 6500 basic lexemes "
                       "in 34 French, Portuguese and Spanish creole languages."),
    "dc:creator": "Fábio Barcellos Granja",
    "dc:identifier": "https://doi.org/10.5281/zenodo.21010342",
    "prov:wasDerivedFrom": "https://github.com/fabio-bg/A-core-vocabulary-database-for-Romance-lexified-creoles",
})
ds.write(LanguageTable=languages, ParameterTable=parameters, FormTable=forms)
ds.add_sources(*sources)
ds.write_sources()
ds.write_metadata()
print(f"languages={len(languages)} parameters={len(parameters)} forms={len(forms)} sources={len(sources)}")
print("refs missing from bibliography:", MISSING_REFS)
