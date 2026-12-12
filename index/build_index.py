#!/usr/bin/env python3
"""Build a searchable index of the LLVG asset library.

Scans Primitives/ and Clipart/, derives per-asset metadata (name, collection,
category, license, attribution, keywords) and writes:
  - index/assets.db    SQLite + FTS5 full-text index
  - index/assets.jsonl portable line-delimited record dump

Run:  python3 index/build_index.py
"""
import json, os, re, sqlite3, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_DIRS = ["Primitives", "Clipart"]
VECTOR_EXT = {".svg", ".ai", ".eps"}
RASTER_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
ALL_EXT = VECTOR_EXT | RASTER_EXT
DB = os.path.join(ROOT, "index", "assets.db")
JSONL = os.path.join(ROOT, "index", "assets.jsonl")

_coll_cache = {}
_manifest_cache = {}

def find_collection(path):
    """Walk up from a file to the nearest collection.json; return (dir, data)."""
    d = os.path.dirname(path)
    while d and d.startswith(ROOT):
        if d in _coll_cache:
            return d, _coll_cache[d]
        cj = os.path.join(d, "collection.json")
        if os.path.isfile(cj):
            try:
                data = json.load(open(cj))
            except Exception:
                data = {}
            _coll_cache[d] = data
            return d, data
        d = os.path.dirname(d)
    return None, {}

def load_manifest(coll_dir):
    if coll_dir in _manifest_cache:
        return _manifest_cache[coll_dir]
    m = {}
    mf = os.path.join(coll_dir, "_manifest.jsonl")
    if os.path.isfile(mf):
        for line in open(mf):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                m[r.get("file")] = r
            except Exception:
                pass
    _manifest_cache[coll_dir] = m
    return m

_camel = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
def tokens(*strings):
    out = []
    for s in strings:
        if not s:
            continue
        s = _camel.sub(" ", str(s))
        for t in re.split(r"[^A-Za-z0-9]+", s):
            t = t.strip().lower()
            if len(t) >= 2:
                out.append(t)
    # dedupe, keep order
    seen, res = set(), []
    for t in out:
        if t not in seen:
            seen.add(t); res.append(t)
    return res

_SKIP_CP = {"200d", "fe0f", "fe0e"}
def emoji_name(stem):
    names = []
    for p in stem.split("-"):
        if p.lower() in _SKIP_CP:
            continue
        try:
            n = unicodedata.name(chr(int(p, 16)))
        except Exception:
            continue
        if "VARIATION SELECTOR" in n or "ZERO WIDTH" in n:
            continue
        names.append(n)
    return " ".join(names)

def describe(path):
    """Return a metadata dict for one asset file."""
    rel = os.path.relpath(path, ROOT)
    ext = os.path.splitext(path)[1].lower()
    stem = os.path.splitext(os.path.basename(path))[0]
    kind = "vector" if ext in VECTOR_EXT else "raster"
    coll_dir, coll = find_collection(path)
    cname = coll.get("name", "")
    license_ = coll.get("license", "unknown")
    source = coll.get("source_url", coll.get("homepage", ""))
    attribution = coll.get("attribution", "")
    category = coll.get("category", "")
    name = stem.replace("_", " ").replace("-", " ").strip()
    extra = []

    if cname == "Bioicons" and coll_dir:
        sub = os.path.relpath(path, coll_dir).split(os.sep)
        # icons/<license>/<Category>/<author>/<file>
        if len(sub) >= 5 and sub[0] == "icons":
            license_ = sub[1]
            category = sub[2].replace("_", " ")
            author = sub[3]
            extra = [category, author]
            attribution = f"Bioicons / {author} ({license_})"
        name = stem
    elif cname == "PhyloPic" and coll_dir:
        man = load_manifest(coll_dir)
        rec = man.get(os.path.basename(path))
        if rec:
            name = rec.get("name", name)
            license_ = rec.get("license", license_)
            attribution = rec.get("attribution") or rec.get("contributor") or attribution
            extra = ["organism", rec.get("contributor", "")]
        category = "organism"
    elif cname == "Twemoji":
        en = emoji_name(stem)
        if en:
            name = en.lower()
            extra = ["emoji", "pictograph"]
    # else lucide / bootstrap / home-grown: defaults are fine

    kw = tokens(name, category, cname, *extra, stem)
    return {
        "path": rel,
        "name": name,
        "collection": cname or "(local)",
        "category": category,
        "kind": kind,
        "license": license_,
        "source": source,
        "attribution": attribution,
        "keywords": " ".join(kw),
    }

def main():
    files = []
    for sd in SCAN_DIRS:
        base = os.path.join(ROOT, sd)
        for dp, _, fns in os.walk(base):
            for fn in fns:
                if os.path.splitext(fn)[1].lower() in ALL_EXT:
                    files.append(os.path.join(dp, fn))
    files.sort()

    # In the public release the SVG collections are a separate
    # bundle; run without them, this script found nothing and replaced the
    # shipped index with an empty one. A filled index is never replaced by an
    # empty one, nor by one less than half its size.
    if not files:
        sys.exit("no assets found under Primitives/ or Clipart/: nothing indexed, the existing index is kept.\n"
                 "The icon collections are a separate download (llvg-assets-<version>.tar.gz on the Zenodo record): "
                 "unpack it beside index/ and run this again.")
    if os.path.exists(DB):
        try:
            n_old = sqlite3.connect(DB).execute("select count(*) from assets").fetchone()[0]
        except Exception:
            n_old = 0
        if n_old > 0 and len(files) < n_old // 2:
            sys.exit(f"the existing index holds {n_old} assets and this scan found {len(files)} files: refusing to replace it "
                     f"(delete index/assets.db first if that is what you want).")

    os.makedirs(os.path.dirname(DB), exist_ok=True)
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE assets(
        id INTEGER PRIMARY KEY, path TEXT, name TEXT, collection TEXT,
        category TEXT, kind TEXT, license TEXT, source TEXT, attribution TEXT,
        keywords TEXT)""")
    con.execute("""CREATE VIRTUAL TABLE assets_fts USING fts5(
        name, keywords, collection, category, license, kind,
        path UNINDEXED, content='assets', content_rowid='id')""")

    recs = []
    with open(JSONL, "w") as jf:
        for i, p in enumerate(files, 1):
            r = describe(p)
            con.execute(
                "INSERT INTO assets(id,path,name,collection,category,kind,license,source,attribution,keywords)"
                " VALUES(?,?,?,?,?,?,?,?,?,?)",
                (i, r["path"], r["name"], r["collection"], r["category"], r["kind"],
                 r["license"], r["source"], r["attribution"], r["keywords"]))
            recs.append(r)
            jf.write(json.dumps(r) + "\n")
    con.execute("INSERT INTO assets_fts(rowid,name,keywords,collection,category,license,kind,path)"
                " SELECT id,name,keywords,collection,category,license,kind,path FROM assets")
    con.commit()

    # summary
    print(f"indexed {len(recs)} assets -> {os.path.relpath(DB, ROOT)}")
    by_coll = {}
    by_lic = {}
    for r in recs:
        by_coll[r["collection"]] = by_coll.get(r["collection"], 0) + 1
        by_lic[r["license"]] = by_lic.get(r["license"], 0) + 1
    print("\nby collection:")
    for k, v in sorted(by_coll.items(), key=lambda x: -x[1]):
        print(f"  {v:6d}  {k}")
    print("\nby license:")
    for k, v in sorted(by_lic.items(), key=lambda x: -x[1]):
        print(f"  {v:6d}  {k}")
    con.close()

if __name__ == "__main__":
    main()
