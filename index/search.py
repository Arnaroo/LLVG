#!/usr/bin/env python3
"""Search the LLVG asset library index.

Full-text search over index/assets.db (built by build_index.py). Matches on
name, keywords, collection, category, license and kind via SQLite FTS5.

Examples:
  python3 index/search.py mouse
  python3 index/search.py "dna helix" --kind vector
  python3 index/search.py arrow --collection lucide --limit 5
  python3 index/search.py cat --license cc0 --license publicdomain
  python3 index/search.py --list-collections
"""
import argparse, os, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "index", "assets.db")

# license tokens that are safe for closed / commercial-journal figures
SAFE_LICENSES = ("cc-0", "cc0", "publicdomain", "mit", "isc", "bsd")


def fts_query(terms):
    """Build an FTS5 MATCH expression: each term is a prefix-AND clause."""
    parts = []
    for t in terms:
        t = t.strip().replace('"', "")
        if not t:
            continue
        # quote to neutralise FTS operators, add prefix match
        parts.append(f'"{t}"*')
    return " AND ".join(parts)


def main():
    ap = argparse.ArgumentParser(description="Search the LLVG asset index.")
    ap.add_argument("terms", nargs="*", help="search words")
    ap.add_argument("--kind", choices=["vector", "raster"], help="filter by kind")
    ap.add_argument("--collection", action="append", default=[],
                    help="filter by collection (repeatable, substring match)")
    ap.add_argument("--license", action="append", default=[],
                    help="filter by license token (repeatable, substring match)")
    ap.add_argument("--safe", action="store_true",
                    help="only PD/CC0/MIT/ISC/BSD (publication-safe, no attribution chains)")
    ap.add_argument("--limit", type=int, default=20, help="max results (default 20)")
    ap.add_argument("--paths", action="store_true", help="print bare relative paths only")
    ap.add_argument("--list-collections", action="store_true",
                    help="list collections with asset counts and exit")
    args = ap.parse_args()

    if not os.path.exists(DB):
        sys.exit(f"index not found: {DB}\nrun: python3 index/build_index.py")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    if args.list_collections:
        for row in con.execute(
                "SELECT collection, COUNT(*) n FROM assets GROUP BY collection ORDER BY n DESC"):
            print(f"  {row['n']:6d}  {row['collection']}")
        return

    where, params = [], []
    if args.terms:
        rows = con.execute(
            "SELECT a.* FROM assets_fts f JOIN assets a ON a.id=f.rowid"
            " WHERE assets_fts MATCH ? ORDER BY rank",
            (fts_query(args.terms),)).fetchall()
    else:
        rows = con.execute("SELECT * FROM assets ORDER BY collection, name").fetchall()

    lic = list(args.license)
    if args.safe:
        lic += list(SAFE_LICENSES)

    out = []
    for r in rows:
        if args.kind and r["kind"] != args.kind:
            continue
        if args.collection and not any(c.lower() in r["collection"].lower()
                                       for c in args.collection):
            continue
        if lic and not any(l.lower() in (r["license"] or "").lower() for l in lic):
            continue
        out.append(r)
        if len(out) >= args.limit:
            break

    if args.paths:
        for r in out:
            print(r["path"])
    else:
        for r in out:
            print(f"{r['path']}")
            print(f"    {r['name']}  [{r['kind']}]  {r['collection']} / "
                  f"{r['category'] or '-'}  ({r['license']})")
            if r["attribution"]:
                print(f"    attr: {r['attribution']}")
    n_total = con.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
    sys.stderr.write(f"\n{len(out)} shown (of {n_total} indexed)\n")
    con.close()


if __name__ == "__main__":
    main()
