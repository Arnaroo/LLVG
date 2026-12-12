# Build provenance, LLVG 2.8.2 "Bewick" (2026-10-26)

How the binaries in `../bin/` were produced. Nothing here is compiled into a
binary, so this file is the record to trust if a banner and this page ever
differ.

| Binary | Platform | Compiler | Build manager | Target | Built on |
|---|---|---|---|---|---|
| `llvg-2.8.2-linux-x86-64-v3` | Linux x86-64, glibc 2.34 or newer | LDC 1.43.0 | DUB | `-mcpu=x86-64-v3` (AVX2; CPUs from 2013 on) | Manjaro Linux, AMD Ryzen 5 4600G, 2026-10-26 |
| `llvg-2.8.2-linux-x86-64` | Linux x86-64, glibc 2.34 or newer | the same | the same | baseline x86-64 (any 64-bit CPU) | the same |
| `llvg-2.8.2-macos-arm64` (in `llvg-2.8.2-macos-arm64.tar.gz`) | macOS 26 or newer, Apple Silicon | LDC 1.43.0 (the official osx-arm64 package; DMD front end 2.113.0, LLVM 22.1.8) | DUB 1.42.0 (the LDC package's) | the compiler's default arm64 | macOS 26.2 on Apple Silicon (a hosted Mac), 2026-12-12; Homebrew's librsvg 2.63.2, cairo 1.18.6 and pango 1.58.2, carried in the tarball |

Flags, every platform: `-O3 -release -boundscheck=off -enable-inlining
-link-defaultlib-shared=false`; no link-time optimisation and no profile-guided
optimisation (both were measured slower or unavailable with this LDC), the D
runtime linked statically, the C libraries (librsvg, cairo, pango, glib and
what they pull in) dynamic, then `strip`. On macOS the two archives of the D
runtime and standard library are loaded whole (`-force_load`), which Apple's
linker needs, and the binary is signed ad hoc. `bin/llvg --doctor` prints the target
and flavour each binary was built with, read back from the build itself.

Each binary carries its compiler's version (`readelf -p .comment
bin/llvg-2.8.2-linux-x86-64-v3`). The Linux binaries pass the 24 verifiers on their build host. The macOS binary
passes 20 on its own, and text measures slightly differently there:
`BUILD_MACOS.md` has the four and the difference. The checksums of the Linux
binaries are in `../bin/SHA256SUMS`; the release's `SHA256SUMS` adds the macOS
tarball and the asset bundle. The evaluation in the paper records
the version and the SHA-256 of the binary it ran (its protocol, section 2).

`install.sh` copies the binary this machine can run to `bin/llvg` (the baseline
build on a Linux CPU without AVX2, by `/proc/cpuinfo`; the arm64 binary on a
Mac), registers `bin/llvg` with Claude Code at user scope and copies the figure
language reference to `~/.claude/skills/llvg/SKILL.md`.
