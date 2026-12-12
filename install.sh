#!/usr/bin/env bash
# LLVG: set this deployment up for Claude Code on this machine.
#
#   bash install.sh          check the runtime, register the MCP server (user
#                            scope), install the skill, run the doctor
#   bash install.sh --check  only report; change nothing
#
# Safe to run again: every step is idempotent. Run it from anywhere, with bash
# (a sync client may strip execute bits).
#
# Linux and macOS (Bewick 2.8). bin/ holds either the deployment's pair
# (bin/llvg for x86-64-v3, bin/llvg-generic for any x86-64) or the public
# release's binaries (bin/llvg-<version>-linux-x86-64-v3, -linux-x86-64,
# and on a Mac bin/llvg with its libraries in ../lib); this script picks the
# one this machine can run and, in the release layout, copies it to bin/llvg.
#
# What LLVG needs at run time (all ordinary packages):
#   required   librsvg, cairo (+ pango, harfbuzz, fontconfig, freetype,
#              gdk-pixbuf, glib, libxml2, which they pull in), the Liberation
#              fonts (ttf-liberation / fonts-liberation / font-liberation cask);
#              the macOS tarball carries the libraries in lib/
#   optional   inkscape (PDF export), sqlite3 (asset search), resvg (second
#              render engine), potrace + imagemagick (TIFF, bitmap trace),
#              poppler (checks a PDF), libreoffice (checks a PowerPoint export),
#              tesseract (reads a reference picture's labels)
#
# Copyright (C) The authors at Biocodecs. MIT licence.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$HERE/bin/llvg"
CHECK=0
[[ "${1:-}" == "--check" ]] && CHECK=1
OS="$(uname -s)"
HAVE_AVX2=1
if [[ "$OS" == Linux && -r /proc/cpuinfo ]] && ! grep -qw avx2 /proc/cpuinfo; then HAVE_AVX2=0; fi
if [[ "$OS" == Darwin ]] && ! sysctl -n hw.optional.avx2_0 2>/dev/null | grep -q 1 && [[ "$(uname -m)" != arm64 ]]; then HAVE_AVX2=0; fi
# the public release's layout: versioned binaries, bin/llvg made from the right one
if [[ ! -f "$BIN" ]]; then
    pick=""
    if [[ "$OS" == Linux ]]; then
        if [[ $HAVE_AVX2 == 1 ]]; then pick=$(ls "$HERE"/bin/llvg-*-linux-x86-64-v3 2>/dev/null | sort -V | tail -1); fi
        [[ -n "$pick" ]] || pick=$(ls "$HERE"/bin/llvg-*-linux-x86-64 2>/dev/null | sort -V | tail -1)
    elif [[ "$OS" == Darwin ]]; then
        pick=$(ls "$HERE"/bin/llvg-*-macos-arm64 2>/dev/null | sort -V | tail -1)
    fi
    if [[ -n "$pick" ]]; then
        if [[ $CHECK == 1 ]]; then echo "   would copy $(basename "$pick") to bin/llvg and register bin/llvg"; BIN="$pick";
        else cp "$pick" "$BIN" && chmod +x "$BIN" && echo "   bin/llvg made from $(basename "$pick")"; fi
    fi
else
    # a tree updated since the last install: a newer versioned binary beside an older bin/llvg
    newest=$(ls "$HERE"/bin/llvg-*-linux-x86-64-v3 "$HERE"/bin/llvg-*-macos-arm64 2>/dev/null | sort -V | tail -1)
    if [[ -n "$newest" ]]; then
        vnew=$(echo "$newest" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
        vold=$("$BIN" --version 2>/dev/null | head -1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
        if [[ -n "$vnew" && -n "$vold" && "$vnew" != "$vold" && "$(printf '%s\n%s\n' "$vold" "$vnew" | sort -V | tail -1)" == "$vnew" ]]; then
            if [[ "$OS" == Linux && $HAVE_AVX2 == 0 ]]; then newest=$(ls "$HERE"/bin/llvg-*-linux-x86-64 2>/dev/null | sort -V | tail -1); fi
            if [[ $CHECK == 1 ]]; then echo "   bin/llvg is $vold; $(basename "$newest") is newer and would replace it";
            else cp "$newest" "$BIN.tmp" && mv -f "$BIN.tmp" "$BIN" && chmod +x "$BIN" && echo "   bin/llvg updated from $vold to $vnew ($(basename "$newest"))"; fi
        fi
    fi
fi
# the deployment's layout: bin/llvg is built for x86-64-v3 (AVX2, CPUs from 2013 on);
# a CPU without AVX2 (an old machine, some virtual ones) runs the baseline build instead
if [[ "$OS" == Linux && $HAVE_AVX2 == 0 && -f "$HERE/bin/llvg-generic" ]]; then
    BIN="$HERE/bin/llvg-generic"
    GENERIC=1
fi
ok()   { printf '  ok    %s\n' "$*"; }
warn() { printf '  warn  %s\n' "$*"; }
fail() { printf '  FAIL  %s\n' "$*"; }

echo "LLVG install: $HERE"
echo "== binary"
[[ "${GENERIC:-0}" == 1 ]] && echo "   this CPU has no AVX2: using bin/llvg-generic (the baseline x86-64 build)"
[[ -f "$BIN" ]] || { fail "bin/llvg is missing: no binary for this machine ($OS $(uname -m)) in $HERE/bin (see README.md, Install)"; exit 1; }
chmod +x "$BIN" 2>/dev/null || true
if out=$("$BIN" --version 2>&1); then
    ok "$(echo "$out" | head -1)"
else
    st=$?
    if [[ $st -eq 132 ]]; then
        fail "$(basename "$BIN") raised SIGILL: this CPU lacks an instruction the build uses. Use bin/llvg-generic (the deployment) or bin/llvg-*-linux-x86-64 (the release): copy it over bin/llvg"
    else
        fail "bin/llvg does not run (exit $st): $out"
        echo "        missing shared libraries are listed by: ldd $BIN | grep 'not found'"
    fi
    echo "== packages (install the runtime, then run this again)"
    if   command -v pacman >/dev/null; then echo "   sudo pacman -S --needed librsvg cairo pango ttf-liberation inkscape sqlite potrace imagemagick poppler tesseract tesseract-data-eng";
    elif command -v apt-get >/dev/null; then echo "   sudo apt-get install librsvg2-2 librsvg2-bin libcairo2 libpango-1.0-0 fonts-liberation inkscape sqlite3 potrace imagemagick poppler-utils tesseract-ocr";
    elif command -v dnf >/dev/null; then echo "   sudo dnf install librsvg2 librsvg2-tools cairo pango liberation-fonts inkscape sqlite potrace ImageMagick poppler-utils tesseract tesseract-langpack-eng";
    elif [[ "$OS" == Darwin ]]; then echo "   the tarball carries librsvg and cairo in lib/; if Gatekeeper refused the binary: xattr -dr com.apple.quarantine $HERE"; echo "   optional: brew install inkscape sqlite potrace imagemagick poppler tesseract; brew install --cask libreoffice font-liberation";
    else echo "   install librsvg, cairo, pango, the Liberation fonts; optionally inkscape, sqlite3, potrace, imagemagick, poppler, tesseract"; fi
    exit 1
fi
if [[ "$OS" == Darwin ]]; then
    missing=$(otool -L "$BIN" 2>/dev/null | grep -c '/opt/homebrew' || true)
    [[ "$missing" == 0 ]] && ok "every library is bundled (otool -L: no Homebrew path)" || warn "$missing libraries still point at Homebrew (otool -L $BIN)"
else
    missing=$(ldd "$BIN" 2>/dev/null | grep -c 'not found' || true)
    [[ "$missing" == 0 ]] && ok "every shared library resolves (ldd)" || warn "$missing shared libraries not found (ldd $BIN)"
fi

echo "== MCP registration (user scope: every project)"
CJ="$HOME/.claude.json"
if [[ -f "$CJ" ]] && grep -q "\"$BIN\"" "$CJ" 2>/dev/null; then
    ok "~/.claude.json already runs $BIN --mcp"
elif [[ $CHECK == 1 ]]; then
    warn "not registered; install.sh would run: claude mcp add --scope user llvg $BIN --mcp"
elif command -v claude >/dev/null; then
    if [[ -f "$CJ" ]] && grep -q '"llvg"' "$CJ"; then
        echo "   an 'llvg' server is registered but points elsewhere; replacing it"
        claude mcp remove --scope user llvg >/dev/null 2>&1 || true
    fi
    if claude mcp add --scope user llvg "$BIN" --mcp >/dev/null 2>&1; then ok "registered: claude mcp add --scope user llvg $BIN --mcp"
    else fail "claude mcp add failed; run it by hand: claude mcp add --scope user llvg $BIN --mcp"; fi
else
    warn "the 'claude' CLI is not on PATH; register by hand: claude mcp add --scope user llvg $BIN --mcp"
fi

echo "== skill"
SK="$HOME/.claude/skills/llvg/SKILL.md"
if [[ -f "$SK" ]] && cmp -s "$SK" "$HERE/skill/SKILL.md"; then
    ok "~/.claude/skills/llvg/SKILL.md is current"
elif [[ $CHECK == 1 ]]; then
    warn "skill missing or out of date; install.sh would copy skill/SKILL.md to $SK"
else
    mkdir -p "$(dirname "$SK")" && cp "$HERE/skill/SKILL.md" "$SK" && ok "copied skill/SKILL.md → $SK"
fi

echo "== doctor"
if "$BIN" --version 2>/dev/null | head -1 | grep -qE 'v(2\.[1-9]|2\.[0-9]{2,}|[3-9]\.)'; then
    LLVG_ASSETS="$HERE" "$BIN" --doctor | sed 's/^/   /' | grep -v '^   LLVG\|^   Copyright\|^   *Arnaroo\|^   $'
else
    warn "bin/llvg is older than 2.1 and has no --doctor (an older binary would run its demo instead); redeploy from Source"
fi
echo
echo "Done. Restart the Claude session (or start one): the 'llvg' skill and the mcp__llvg__* tools appear."
echo "Try it from the shell first, if you like: the README's first figure takes one command."
