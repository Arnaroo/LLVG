# Licensing

LLVG is an open interface around a closed engine. Three licences apply, by part:

| Part | Where | Licence |
|---|---|---|
| The binaries: `llvg` for Linux x86-64 (an AVX2 build and a baseline build) and for macOS arm64 | `bin/`, the release assets, the Zenodo deposit | [CC BY-NC-ND 4.0](LICENSE): free for non-commercial use, unmodified, with credit |
| The MCP interface: the tool schemas and the server's orientation text, as the binary emits them | `spec/` | [MIT](LICENSES/MIT.md) |
| The installer, the client that drives a server, the release scripts | `install.sh`, `tools/` | [MIT](LICENSES/MIT.md) |
| The figure language reference and the other written documentation | `skill/SKILL.md`, `README.md`, `docs/` | [CC BY 4.0](LICENSES/CC-BY-4.0.md) |
| The asset index and the icon collections (a separate download; see README.md) | `index/assets.db`, the asset bundle | the index under MIT; each collection under its own licence, recorded per file in the index and listed in `ATTRIBUTIONS.md` |

**The engine's source code** (the D sources that build `llvg`) is not in this
repository. It is closed, and available to a journal's editor and reviewers on
request, confidentially. Every result in the paper can be reproduced with the
free binary and the open scripts here.

**What the licence does not touch.** A figure you make with LLVG is yours, under
whatever terms you choose; the binary's NoDerivatives clause concerns the
binary, not its output. An icon placed from the asset index keeps that icon's
licence: `asset_search` filters by licence class, `asset_place` reports the
credit line, and `figure_describe` puts it in the draft legend.

Copyright (C) The authors at Biocodecs

Development of this tool was supported by UWA and CNRS. For commercial use
or other licensing opportunities, please contact UWA and CNRS.

Companies can try the tool for non-commercial purposes for 2 weeks, after
which the use will default to commercial and licensing must be sought.

**Reviewer access to the source:** the corresponding author in `CITATION.cff`.
