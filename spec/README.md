# The MCP interface, as the binary emits it

`llvg --mcp` is a Model Context Protocol server over stdio (newline-delimited
JSON-RPC 2.0, protocol version 2024-11-05). The two files here are taken from
the release binary itself by `tools/dump_spec.sh`, so they describe exactly what
this version answers:

- `tools.json`: the reply to `tools/list`, every tool with its description and
  its JSON Schema of arguments (64 tools in 2.8.2).
- `server_instructions.md`: the `instructions` field of the `initialize` reply,
  the orientation a client receives before it has read the figure language
  reference.

The figure document language itself, which most tools take as text, is
specified in `../skill/SKILL.md` (the model-facing manual; CC BY 4.0). A client
that drives the server from the shell is `../tools/llvgctl.py`.

A tool call that takes long (a build with many attempts, a callout placement, a
render) sends `notifications/progress` lines when the client passed a
`_meta.progressToken`. Images come back inline as base64 PNG content blocks.

In this release the two files are reworded where the binary's own text used a
long dash (29 description strings in `tools.json`, one sentence of the
instructions); nothing else differs from what the binary answers.

These files are under the MIT licence (`../LICENSES/MIT.md`).
