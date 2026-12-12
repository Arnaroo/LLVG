# The macOS arm64 build

The `llvg` binary for macOS (Apple Silicon) comes as its own tarball on the
release page, `llvg-<version>-macos-arm64.tar.gz` (not in `../bin/`, which holds
the Linux binaries). It is built from the closed D source on a Mac with the
recipe below, then its Homebrew libraries are bundled beside it so the tarball
runs on a Mac without Homebrew. It needs macOS 26 or newer: the libraries it
carries are Homebrew's builds for that system, and the tarball's
`THIRD_PARTY_LICENSES.txt` names each one with its version, licence and source.
This page records the recipe and what differs from the Linux build; the source
itself is not published (`../LICENSING.md`).

## What the binary needs at run time

LLVG links **librsvg** and **cairo** in-process (geometry, scene fields,
previews, text measurement), which pull in pango, harfbuzz, fontconfig,
freetype, gdk-pixbuf, glib, libxml2 and their dependencies. The tarball
`llvg-<version>-macos-arm64.tar.gz` carries them under `lib/` with their
install names rewritten to `@executable_path/../lib/`, so

```
tar xzf llvg-2.8.2-macos-arm64.tar.gz
llvg-macos/bin/llvg --doctor
```

works as unpacked. The optional tools come from Homebrew when you want them:

```
brew install inkscape sqlite potrace imagemagick poppler tesseract
brew install --cask libreoffice font-liberation
```

(inkscape for PDF export; sqlite for the asset index; potrace and imagemagick
for TIFF export and bitmap tracing; poppler to check an exported PDF; libreoffice
to check a PowerPoint export; tesseract to read a reference picture's labels;
the Liberation fonts so text measures as it prints. `bin/llvg --doctor` lists
what it finds.)

Gatekeeper: the binary is not signed with an Apple developer certificate. On
first run macOS may refuse it; allow it once with

```
xattr -dr com.apple.quarantine llvg-macos
```

or through System Settings, Privacy and Security.

## The build recipe (for the record)

Toolchain, on the build host: macOS 26 on Apple Silicon; Homebrew's `librsvg`,
`cairo`, `pkg-config`, `dub` and `dylibbundler`; LDC from the official tarball,
the same version as the Linux binaries (`BUILD_PROVENANCE.md`).

```
brew install dub pkg-config librsvg cairo dylibbundler
curl -fsSLO https://github.com/ldc-developers/ldc/releases/download/v1.43.0/ldc2-1.43.0-osx-arm64.tar.xz
tar -xJf ldc2-1.43.0-osx-arm64.tar.xz && mv ldc2-1.43.0-osx-arm64 ~/ldc2
export PATH=$HOME/ldc2/bin:/opt/homebrew/bin:$PATH
```

Build (from the source kit's directory; the `macos` configuration in `dub.json`
adds `-L/opt/homebrew/lib`):

```
DFLAGS="-O3 -boundscheck=off -enable-inlining -link-defaultlib-shared=false" \
  dub build -b release --config=macos --compiler=ldc2 --force
```

Two things the official LDC 1.43.0 package needs on macOS, both done by the
kit's build script: its import directory is named relative to where the
compiler runs, so the script makes a link beside the source directory; and
Apple's linker does not pull the runtime's weak symbols out of the archives, so
both are loaded whole (`-Xcc=-Wl,-force_load,<ldc>/lib/libdruntime-ldc.a`, and
the same for `libphobos2-ldc.a`).

There is no `-mcpu` flag: the Linux builds are tuned for x86-64-v3, the Mac
build for the compiler's default arm64 target. The D runtime is linked
statically; the C libraries stay dynamic and are bundled by `package-macos.sh`
(dylibbundler over `bin/llvg`, install names rewritten, LC_RPATH deduplicated,
ad hoc code signature), which also writes the tarball and its SHA-256.

Verification on the build host (2026-12-12, macOS 26.2): `bin/llvg --version`
names the version and codename; `--doctor` reports `build: arm64 (Apple
Silicon; Bewick 2.8)`; the server lists its 64 tools; seven test documents
build; and 20 of the 24 `--<codename>` verifiers pass, with the
Liberation fonts and the asset bundle in place. Of the four that do not,
`--north` compares a render with resvg, which the host did not have;
`--nightingale` and `--bertin` compare test documents with renders made on
Linux; and `--iwasa` checks where librsvg puts the middle baseline of a text
(0.3384 em on the Mac, where the slide export expects 0.2837).

## What differs from the Linux build

On a Mac the text is measured by the system's font engine, and the numbers are
not those of the Linux build: with the Liberation fonts installed on both, the
word 'LLVG' at 12 units advances 30.69 units on the Mac and 31.00 on Linux,
one per cent apart. So the same figure document can lay out slightly
differently, the lint can count differently (one test document: 13
warnings on the Mac, 16 on Linux), and a text on a PowerPoint slide can sit
about 0.05 em off its place in the SVG. A document built twice on one platform
gives the same figure both times. For a figure that must be the same on every
machine, build it on one platform; a later version is meant to measure text
alike on both.
