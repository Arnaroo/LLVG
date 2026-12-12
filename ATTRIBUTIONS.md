# Attributions & licenses: LLVG asset library

LLVG's asset library is third-party open-licensed artwork used as building blocks
(in the deployment it sits under `Primitives/` here; in the public release it is the
separate asset bundle `llvg-assets-<version>.tar.gz`, which unpacks to the same
layout). Every collection's exact terms live in its `collection.json`
(and, where licensing is per-file, in the file path or a `_manifest.jsonl`).
The searchable index (`index/assets.db`) records the precise license for **each
asset** so you can filter by it.

## Quick license map

| Collection | Path | License(s) | Attribution required? |
|---|---|---|---|
| **Bioicons** | `Primitives/bio/bioicons/` | per-file: CC0, CC-BY-3.0/4.0, CC-BY-SA-3.0/4.0, MIT, BSD | Yes for CC-BY*; **ShareAlike** for CC-BY-SA* |
| **Lucide** | `Primitives/general/lucide/` | ISC | No (permissive) |
| **Bootstrap Icons** | `Primitives/general/bootstrap/` | MIT | No (permissive) |
| **PhyloPic** | `Primitives/organisms/phylopic/` | per-file: CC0 / PD / CC-BY (no SA/NC fetched) | Yes for CC-BY (see `_manifest.jsonl`) |
| **Twemoji** | `Primitives/emoji/twemoji/` | CC-BY 4.0 (graphics) | Yes |

## Publication guidance

- **Safe everywhere:** CC0, Public Domain, MIT, ISC, BSD.
- **CC-BY:** fine for journals; **credit the source** in the figure legend /
  acknowledgements.
- **CC-BY-SA (some Bioicons):** ShareAlike is viral on derivatives; avoid for
  closed/all-rights-reserved figures unless you can comply. Filter them out in
  search with `--license` (see `index/README` / `search.py`).
- Avoid mixing a ShareAlike asset into a figure you intend to license restrictively.

## Required attribution strings

- **Bioicons:** "Icons from Bioicons (https://bioicons.com); individual authors
  and licenses as recorded per file." (See `bio/bioicons/icons/authors.json`.)
- **Servier Medical Art** (included via Bioicons CC-BY-3.0): "Images by Servier
  Medical Art (https://smart.servier.com/), CC BY."
- **PhyloPic:** credit the per-image contributor listed in
  `organisms/phylopic/_manifest.jsonl` for any CC-BY silhouette used.
- **Twemoji:** "Twemoji © Twitter/jdecked, CC-BY 4.0
  (https://github.com/jdecked/twemoji)."
- **Lucide:** "Lucide (https://lucide.dev), ISC."
- **Bootstrap Icons:** "Bootstrap Icons (https://icons.getbootstrap.com), MIT."

## Not yet included

- **NIH BioArt** (public domain): its site is a client-rendered SPA with no
  sitemap/listing API and its content is largely 3D-raster PNG; deferred pending
  a targeted fetch.
- **Openclipart** (CC0): its bulk/search API is currently returning errors;
  Twemoji was substituted for general clipart. Revisit if the API recovers.

_Last updated: 2026-06-21._
