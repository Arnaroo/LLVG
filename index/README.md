# LLVG asset index

A searchable index of the asset library (`Primitives/`, and `Clipart/` where it exists).
In the public release the SVG collections are a separate download, the asset bundle
`llvg-assets-<version>.tar.gz` on the Zenodo record: `assets.db` ships in the
repository and `asset_search` works from it alone; `asset_place` needs the files.
Unpack the bundle so that `Primitives/` sits beside `index/`, or point `LLVG_ASSETS`
at the directory holding both.

## Files

- `build_index.py`: scans the asset trees, derives per-asset metadata and writes:
  - `assets.db`: SQLite database with an FTS5 full-text index
  - `assets.jsonl`: portable line-delimited dump (one record per asset)
- `search.py`: command-line search over `assets.db`

Both `assets.db` and `assets.jsonl` are generated; rebuild them any time you
add or remove assets.

## Rebuild

```sh
python3 index/build_index.py
```

This rescans `Primitives/` and `Clipart/`, recreating `assets.db` and
`assets.jsonl` from scratch, then prints a summary by collection and license.
Without the collections it finds nothing and keeps the existing index (it never
replaces a filled index with an empty one, nor with one less than half its size).

## Search

```sh
python3 index/search.py mouse                       # any kind, all collections
python3 index/search.py "dna helix" --kind vector   # vectors only
python3 index/search.py arrow --collection lucide    # one collection
python3 index/search.py cat --safe                   # publication-safe licenses only
python3 index/search.py heart --collection twemoji   # emoji resolve to names
python3 index/search.py --list-collections           # counts per collection
python3 index/search.py arrow --paths                # bare relative paths (for piping)
```

Flags: `--kind {vector,raster}`, `--collection` (repeatable, substring),
`--license` (repeatable, substring), `--safe`, `--limit N`, `--paths`.

`--safe` keeps only PD / CC0 / MIT / ISC / BSD assets: no attribution chains,
fine for closed or commercial-journal figures. Everything else (CC-BY, CC-BY-SA)
requires attribution; see `../ATTRIBUTIONS.md`.

## Record schema

Each row / JSONL record: `path`, `name`, `collection`, `category`, `kind`
(vector|raster), `license`, `source`, `attribution`, `keywords`.

Metadata is derived per collection: Bioicons from its
`icons/<license>/<Category>/<author>/` path, PhyloPic from its
`_manifest.jsonl`, Twemoji codepoint filenames resolved to Unicode names,
others from filename + `collection.json`.
