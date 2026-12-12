#!/usr/bin/env python3
"""llvgctl: a private LLVG MCP server per working directory, driven from the shell.

Every Claude session's subagents share the session's one `llvg` MCP server (one
canvas), so parallel probes use this bridge instead: each working directory gets
its own `llvg --mcp` process behind a Unix socket, and each call returns exactly
what the MCP tool returns (the JSON text, and any inline PNG saved to a file).

  llvgctl.py start DIR                      start a server for DIR (idempotent)
  llvgctl.py call  DIR TOOL [JSON|@file]    call a tool; prints the reply, saves images
  llvgctl.py build DIR FILE.fig [DPI]       figure_build with the document read from FILE
  llvgctl.py tools DIR                      list the tools with their descriptions
  llvgctl.py stop  DIR                      stop the server

The binary: $LLVG_BIN, else bin/llvg beside this repository, else `llvg` on PATH.
Linux and macOS. MIT licence (the LLVG repository, github.com/Arnaroo/LLVG).
"""
import base64, json, os, socket, subprocess, sys, time

def _find_llvg():
    """LLVG_BIN if set; else bin/llvg beside this repository; else `llvg` on PATH."""
    e = os.environ.get("LLVG_BIN")
    if e:
        return e
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "bin", "llvg"), os.path.join(here, "bin", "llvg")):
        if os.access(cand, os.X_OK):
            return os.path.abspath(cand)
    return "llvg"


LLVG = _find_llvg()
TIMEOUT = 600


def sock_path(d):
    """One socket per working directory, named by a hash (paths exceed the 104/108-byte limit).
    Linux: an abstract socket (no file). Elsewhere (macOS): a file under the temporary directory."""
    import hashlib, tempfile
    h = hashlib.md5(os.path.abspath(d).encode()).hexdigest()[:16]
    if sys.platform.startswith("linux"):
        return "\0llvgctl-" + h
    return os.path.join(tempfile.gettempdir(), "llvgctl-" + h + ".sock")


def _unlink_sock(p):
    if not p.startswith("\0"):
        try:
            os.unlink(p)
        except OSError:
            pass


def alive(d):
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.connect(sock_path(d))
        s.close()
        return True
    except OSError:
        return False


def serve(d):
    """Daemon body: own an llvg --mcp child, answer one request per connection."""
    d = os.path.abspath(d)
    child = subprocess.Popen([LLVG, "--mcp"], cwd=d, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True, bufsize=1)
    nid = [0]

    def rpc(method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            nid[0] += 1
            msg["id"] = nid[0]
        child.stdin.write(json.dumps(msg) + "\n")
        child.stdin.flush()
        if notify:
            return None
        while True:
            line = child.stdout.readline()
            if not line:
                return {"error": {"message": "llvg exited"}}
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if m.get("id") == nid[0]:
                return m

    rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                       "clientInfo": {"name": "llvgctl", "version": "1"}})
    rpc("notifications/initialized", notify=True)
    p = sock_path(d)
    _unlink_sock(p)                      # a stale socket file from a server that died
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(p)
    srv.listen(4)
    with open(os.path.join(d, ".llvg.pid"), "w") as f:
        f.write(str(os.getpid()))
    while True:
        conn, _ = srv.accept()
        with conn:
            try:
                buf = b""
                while not buf.endswith(b"\n"):
                    chunk = conn.recv(1 << 20)
                    if not chunk:
                        break
                    buf += chunk
                if not buf.strip():
                    continue            # a liveness probe: connect and close
                try:
                    req = json.loads(buf.decode())
                except ValueError:
                    conn.sendall(b'{"error":{"message":"bad request"}}\n')
                    continue
                if req.get("op") == "stop":
                    conn.sendall(b'{"ok":true}\n')
                    child.stdin.close()
                    child.wait(timeout=10)
                    _unlink_sock(p)
                    return
                if req.get("op") == "tools":
                    r = rpc("tools/list", {})
                else:
                    r = rpc("tools/call", {"name": req["tool"], "arguments": req.get("args", {})})
                conn.sendall((json.dumps(r) + "\n").encode())
            except OSError:
                continue                # the client went away; keep serving


def request(d, obj):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(TIMEOUT)
    s.connect(sock_path(d))
    s.sendall((json.dumps(obj) + "\n").encode())
    buf = b""
    while not buf.endswith(b"\n"):
        chunk = s.recv(1 << 22)
        if not chunk:
            break
        buf += chunk
    s.close()
    return json.loads(buf.decode())


def start(d):
    os.makedirs(d, exist_ok=True)
    if alive(d):
        print("already running for", os.path.abspath(d))
        return
    if os.fork() == 0:
        os.setsid()
        if os.fork() == 0:
            devnull = os.open(os.devnull, os.O_RDWR)
            for fd in (0, 1, 2):
                os.dup2(devnull, fd)
            serve(d)
        os._exit(0)
    for _ in range(200):
        if alive(d):
            print("llvg server started for", os.path.abspath(d))
            return
        time.sleep(0.05)
    sys.exit("server did not start")


def show(d, tool, r):
    if "error" in r and r.get("error"):
        print("PROTOCOL ERROR:", json.dumps(r["error"]))
        return
    res = r.get("result", {})
    if res.get("isError"):
        print("TOOL ERROR:")
    imgdir = os.path.join(os.path.abspath(d), "img")
    os.makedirs(imgdir, exist_ok=True)
    n = len(os.listdir(imgdir))
    for block in res.get("content", []):
        if block.get("type") == "text":
            t = block["text"]
            if len(t) > 30000:
                full = os.path.join(imgdir, f"{tool}-{n:03d}.json")
                with open(full, "w") as f:
                    f.write(t)
                t = t[:30000] + f"\n… [reply truncated; full text in {full}]"
            print(t)
        elif block.get("type") == "image":
            path = os.path.join(imgdir, f"{tool}-{n:03d}.png")
            n += 1
            with open(path, "wb") as f:
                f.write(base64.b64decode(block["data"]))
            print("IMAGE:", path)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    op, d = sys.argv[1], sys.argv[2]
    if op == "start":
        start(d)
    elif op == "stop":
        try:
            request(d, {"op": "stop"})
            print("stopped")
        except OSError:
            print("not running")
    elif op == "tools":
        r = request(d, {"op": "tools"})
        for t in r.get("result", {}).get("tools", []):
            print(f"- {t['name']}: {t.get('description', '')}\n  params: {json.dumps(t.get('inputSchema', {}).get('properties', {}))}")
    elif op == "call":
        tool = sys.argv[3]
        arg = sys.argv[4] if len(sys.argv) > 4 else "{}"
        if arg.startswith("@"):
            with open(arg[1:]) as f:
                arg = f.read()
        show(d, tool, request(d, {"tool": tool, "args": json.loads(arg)}))
    elif op == "build":
        with open(sys.argv[3]) as f:
            doc = f.read()
        args = {"doc": doc}
        if len(sys.argv) > 4:
            args["dpi"] = float(sys.argv[4])
        show(d, "figure_build", request(d, {"tool": "figure_build", "args": args}))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
