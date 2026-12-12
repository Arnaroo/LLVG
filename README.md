# LLVG

**LLM-assisted Layered Vector Graphics for scientific figures.** An engine and
MCP server that lets an AI agent draw editable, publication-ready figures.

The agent writes a short **figure document**: what is in the figure and how its
parts relate (panels, columns, lanes, flows, rings; arrows, strands, callouts,
zones; charts from their values; pictures and icons), with no coordinates. A
deterministic engine lays it out, composes it, renders it as strict SVG 1.1
with text kept as text, and **measures** the result: a lint of overlaps,
crossings, small type and ambiguous colours; a debug overlay; a comparison with
a sketch or a published picture. The agent corrects from those measurements,
by patching lines, and everything reflows. The figure then exports at a
journal's printed width as PDF, PNG or TIFF, or as a PowerPoint slide of native
shapes and live text, with an alt text, a draft legend and its provenance
written from the document.

| | |
|---|---|
| **Version** | 2.8.2 "Bewick" (2026-10-26) |
| **Platforms** | Linux x86-64 (an AVX2 build and a baseline build); macOS 26 or newer on Apple Silicon |
| **Interface** | a Model Context Protocol server (`llvg --mcp`, 64 tools) and a command line |
| **Licences** | binaries CC BY-NC-ND 4.0; specification and scripts MIT; documentation CC BY 4.0 ([LICENSING.md](LICENSING.md)) |
| **Cite** | [CITATION.cff](CITATION.cff); Zenodo DOI [10.5281/zenodo.25124650](https://doi.org/10.5281/zenodo.25124650) (all versions) |

The engine's source is closed and available to editors and reviewers on
request. Everything an agent or a person touches is here: the interface and
the language.

## Install

**Linux.** Clone or download this repository, then

```
bash install.sh
```

It picks the binary this CPU can run (`bin/llvg-2.8.2-linux-x86-64-v3` on a CPU
with AVX2, from 2013 on; `bin/llvg-2.8.2-linux-x86-64` otherwise), copies it to
`bin/llvg`, registers the MCP server with Claude Code at user scope, copies the
figure language reference to `~/.claude/skills/llvg/SKILL.md` and runs
`bin/llvg --doctor`. The runtime is ordinary packages:

```
Arch / Manjaro   sudo pacman -S --needed librsvg cairo pango ttf-liberation inkscape sqlite potrace imagemagick poppler libreoffice-fresh tesseract tesseract-data-eng
Debian / Ubuntu  sudo apt-get install librsvg2-2 librsvg2-bin libcairo2 libpango-1.0-0 fonts-liberation inkscape sqlite3 potrace imagemagick poppler-utils libreoffice-impress tesseract-ocr
Fedora           sudo dnf install librsvg2 librsvg2-tools cairo pango liberation-fonts inkscape sqlite potrace ImageMagick poppler-utils libreoffice-impress tesseract tesseract-langpack-eng
```

librsvg, cairo and the Liberation fonts are required; the rest is optional by
feature (Inkscape for PDF, sqlite for the asset index, ImageMagick for TIFF,
poppler to check a PDF, LibreOffice to check a PowerPoint export, tesseract to
read a reference picture's labels). The binaries need glibc 2.34 or newer.

**macOS (Apple Silicon, macOS 26 or newer).** Download `llvg-2.8.2-macos-arm64.tar.gz` from the
release, unpack it and run `bash install.sh` inside. The tarball carries librsvg,
cairo and their dependencies under `lib/`, so nothing else is required;
[docs/BUILD_MACOS.md](docs/BUILD_MACOS.md) lists the optional tools and the
Gatekeeper step. On a Mac the system's font engine measures the text, so a
document can lay out slightly differently than on Linux; the same page says
by how much.

**Windows.** The Linux binary under WSL 2: [docs/WINDOWS.md](docs/WINDOWS.md).

**Any MCP client.** `bin/llvg --mcp` speaks JSON-RPC 2.0 over stdio (protocol
2024-11-05). Point the client at it, and give it [skill/SKILL.md](skill/SKILL.md)
as the language reference; the server sends a short orientation on
`initialize` for a client that has not read it. [spec/](spec/) holds the tool
schemas as the binary emits them.

Then restart the Claude session: the `llvg` skill and the `mcp__llvg__*` tools
appear.

## First figure

From the shell, without any agent. Save these lines as `first.fig`:

```
// first.fig: three steps of a pathway and how they relate
figure 360 auto minpt=6
row gap=30:
  s = node "Stress" w=80 h=30
  k = node "Kinase" w=80 h=30
  t = node "Translation" w=96 h=30
arrow s -> k
arrow k -| t
```

Then

```
bin/llvg --build first.fig --out /tmp/llvg
```

writes `/tmp/llvg/first.{svg,png,lint.txt}` and prints the lint counts:

![The first figure: three rounded boxes in a row, Stress, Kinase and Translation, with an arrow from the first to the second and an inhibition from the second to the third](docs/first_figure.png)

The document holds no coordinates: a row, three nodes and two relations. Make
the figure narrower than its content and the build says by how much it
overflows; change a label and everything reflows.

In a Claude session, ask for a figure ("a two-panel schematic of translation
initiation, single column width for Bioinformatics Advances") and the agent
writes the document, builds it, reads the lint and the picture, patches and
exports. [skill/SKILL.md](skill/SKILL.md) is the full language reference.
Example figures follow in a later release.

## What is here

```
bin/                 the binaries and SHA256SUMS (install.sh copies the right one to bin/llvg)
install.sh           Linux and macOS: pick the binary, register the server, install the skill, doctor
skill/SKILL.md       the figure document language reference, the model-facing manual (CC BY 4.0)
spec/                the MCP tools and the server's orientation, as the binary emits them (MIT)
tools/llvgctl.py     a private server per working directory, driven from the shell (parallel agents)
tools/dump_spec.sh   regenerates spec/ from a binary
docs/                the macOS build recipe, the build provenance, the Windows note
index/assets.db      the search index of 11,658 assets: five open-licence collections and LLVG's own icons (see below)
ATTRIBUTIONS.md      the collections' licences and required credit lines
CITATION.cff, .zenodo.json, RELEASE_NOTES.md, LICENSE, LICENSES/, LICENSING.md
```

**The asset bundle.** `asset_search` works from `index/assets.db` alone;
`asset_place` needs the SVG files, which are 485 MB across five collections
(Bioicons, Lucide, Bootstrap Icons, PhyloPic, Twemoji). They are a separate
download from the release page (`llvg-assets-2.8.2.tar.gz`): unpack it in this
directory so that `Primitives/` sits beside `index/`, or point `LLVG_ASSETS` at
the directory that holds both. Each icon keeps its own licence, recorded per
file in the index; `asset_search` filters by licence class and `asset_place`
reports the credit line.

## Command line

```
bin/llvg --mcp                     the MCP server (stdio; logs in <tmp>/llvg_mcp.log)
bin/llvg --doctor                  check this machine; exit 0 when a session can work
bin/llvg --build FILE.fig [--out DIR] [--dpi N] [--export png,tif,pdf,pptx] [--check]
bin/llvg --pptx FILE.svg [--out FILE.pptx] [--width MM] [--check]
bin/llvg --check-pptx FILE.pptx --svg FILE.svg
bin/llvg --describe FILE.fig [--json]      the figure in words: alt text, description, draft legend, provenance
bin/llvg --source FILE.svg [--check]       the document an LLVG SVG carries
bin/llvg --reference IMAGE [--region x,y,w,h] [--json] [--out SEED.fig]
bin/llvg --bench FILE.fig
bin/llvg --version                 the version, the codename and the licence
```

`LLVG_THREADS=n` caps the threads on a shared machine; `LLVG_ASSETS=DIR` names
the asset directory.

## The paper

A paper describing LLVG and evaluating it against a same-model baseline that
writes SVG with a renderer and no engine, and against the published systems
that can be run, is in preparation (N. E. Shirokikh and A. Cleynen). Example
figures and the evaluation's materials follow in later releases.

## Contact

The corresponding author in [CITATION.cff](CITATION.cff), for reviewer access
to the source or for anything else. Issues on this repository are welcome for
defects and for the documentation.

## Licence

The binaries are released under the Creative Commons
Attribution-NonCommercial-NoDerivatives 4.0 International licence
([LICENSE](LICENSE)). The interface specification and the scripts are MIT, and
the documentation is CC BY 4.0
([LICENSING.md](LICENSING.md)). The engine's source code is not distributed.
A figure you make with LLVG is yours, under whatever terms you choose.

Copyright (C) The authors at Biocodecs

Development of this tool was supported by UWA and CNRS. For commercial use or other licensing opportunities, please contact UWA and CNRS.

Companies can try the tool for non-commercial purposes for 2 weeks, after which the use will default to commercial and licensing must be sought.
