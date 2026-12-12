# LLVG 2.8.2 "Bewick"

First public release.

LLVG is an engine and MCP server that lets an AI agent draw editable, publication-ready scientific
figures. The agent writes a figure document of structure and relations, with no coordinates; the
engine lays it out, renders it as strict SVG 1.1 with text kept as text, and measures the result.

- Figure documents: panels, columns, lanes, flows, rings and sectors; arrows, strands, callouts
  and zones; pictures and open-licence icons as leaves.
- Data panels drawn from their values: bars, lines, points, boxes, violins, histograms, densities,
  traces and heat maps.
- A lint of overlaps, crossings, small type and ambiguous colours, and a comparison with a sketch
  or a published picture.
- Journal pages at the printed width, with lettered panels and the journal's limits checked.
- Exports as PDF, PNG or TIFF, or as a PowerPoint slide of native shapes and live text.
- An alt text, a draft legend and the provenance, written from the document.
- 64 MCP tools and a command line.

## Downloads

| File | Platform |
|---|---|
| `llvg-2.8.2-linux-x86-64-v3` | Linux x86-64 with AVX2, glibc 2.34 or newer |
| `llvg-2.8.2-linux-x86-64` | Linux x86-64, any CPU, glibc 2.34 or newer |
| `llvg-2.8.2-macos-arm64.tar.gz` | macOS 26 or newer, Apple Silicon |
| `llvg-assets-2.8.2.tar.gz` | the icon collections that `asset_place` draws from |

Verify with `sha256sum -c SHA256SUMS --ignore-missing`. Install with `bash install.sh`; the README has the rest.
On macOS the system's font engine measures the text, so a document can lay out slightly
differently than on Linux (`docs/BUILD_MACOS.md`).

Licence: CC BY-NC-ND 4.0 (binaries; source not distributed); the open parts MIT and CC BY 4.0
(`LICENSING.md`). Citation: see `CITATION.cff`.
