import json, re
from pycldf import Dataset
ROOT = __import__("pathlib").Path(__file__).resolve().parent.parent
ds = Dataset.from_metadata(ROOT / "cldf" / "Wordlist-metadata.json")
h = lambda s: s.replace("_", "-")
langs = [dict(id=h(r["ID"]), name=r["Name"], lat=r["Latitude"] and float(r["Latitude"]),
              lon=r["Longitude"] and float(r["Longitude"]), lexifier=r["Lexifier"], region=r["Region"],
              lexi=r["Is_Lexifier"], glottocode=r["Glottocode"] or "") for r in ds["LanguageTable"]]
params = [dict(id=h(r["ID"]), name=r["Name"], cls=r["Semantic_Class"] or "") for r in ds["ParameterTable"]]
forms = [[h(r["Language_ID"]), h(r["Parameter_ID"]), r["Form"], r["Value"], r["Comment"] or "",
          (r["Source"] or [""])[0]] for r in ds["FormTable"]]
def clean(v):
    v = re.sub(r"\\([`'^\"~])\{?(\w)\}?", lambda m: {"'":"\u0301","`":"\u0300","^":"\u0302","\"":"\u0308","~":"\u0303"}[m.group(1)] and __import__("unicodedata").normalize("NFC", m.group(2)+{"'":"\u0301","`":"\u0300","^":"\u0302","\"":"\u0308","~":"\u0303"}[m.group(1)]), v)
    return re.sub(r"[{}]", "", v).replace("\\&", "&").strip()
srcs = []
for s in ds.sources:
    d = {k: clean(str(v)) for k, v in s.items()}
    srcs.append(dict(id=s.id, type=s.genre, label=d.get("label", s.id), citation=d.get("citation", ""),
                     title=d.get("title", ""), author=d.get("author", ""), year=d.get("year", ""),
                     url=d.get("url", "") or (("https://doi.org/" + d["doi"]) if d.get("doi") else ""),
                     missing=d.get("title","").startswith("[Reference not")))
json.dump(dict(languages=langs, parameters=params, forms=forms, sources=srcs),
          open(ROOT / "web" / "data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"wrote web/data.json ({len(forms)} forms)")
