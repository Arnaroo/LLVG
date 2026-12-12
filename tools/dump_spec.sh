#!/usr/bin/env bash
# dump_spec.sh: write spec/tools.json and spec/server_instructions.md from a binary.
#   bash tools/dump_spec.sh [path/to/llvg]     (default: bin/llvg beside this repository)
# The two files are exactly what the server answers to initialize and tools/list.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="${1:-$HERE/bin/llvg}"
OUT="$HERE/spec"
mkdir -p "$OUT"
printf '%s\n%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"dump_spec","version":"1"}}}' \
 '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
 | "$BIN" --mcp 2>/dev/null > "$OUT/.raw.jsonl"
python3 - "$OUT" <<'PY'
import json, sys, os
out = sys.argv[1]
msgs = [json.loads(l) for l in open(os.path.join(out, ".raw.jsonl")) if l.strip()]
init = next(m for m in msgs if m.get("id") == 1)["result"]
tools = next(m for m in msgs if m.get("id") == 2)["result"]["tools"]
info = init.get("serverInfo", {})
with open(os.path.join(out, "tools.json"), "w") as f:
    json.dump({"server": info, "protocolVersion": init.get("protocolVersion"),
               "tools": tools}, f, indent=2, ensure_ascii=False)
    f.write("\n")
with open(os.path.join(out, "server_instructions.md"), "w") as f:
    f.write("# Server instructions (the `initialize` reply's `instructions`)\n\n")
    f.write("Server: %s %s. Protocol %s. %d tools.\n\n" % (info.get("name"), info.get("version"),
            init.get("protocolVersion"), len(tools)))
    f.write(init.get("instructions", "").rstrip() + "\n")
print("%d tools; server %s %s" % (len(tools), info.get("name"), info.get("version")))
PY
rm -f "$OUT/.raw.jsonl"
