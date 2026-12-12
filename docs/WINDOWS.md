# Windows

There is no native Windows build of LLVG in this release. LLVG links librsvg,
cairo and pango in-process, and on Windows those come through MSYS2, a
toolchain and a runtime that the authors do not maintain and cannot verify.

The Linux binary runs under the Windows Subsystem for Linux (WSL 2) with
Ubuntu, which is what we recommend:

```
wsl --install -d Ubuntu            # once, from PowerShell; then open Ubuntu
sudo apt-get install librsvg2-2 librsvg2-bin libcairo2 libpango-1.0-0 fonts-liberation \
     inkscape sqlite3 potrace imagemagick poppler-utils libreoffice-impress tesseract-ocr
```

then follow the Linux steps in `../README.md` inside the Ubuntu shell. Claude
Code running in WSL registers the server as on Linux; Claude Code running on
the Windows side can reach it with `wsl` as the command:

```
claude mcp add --scope user llvg wsl -- /home/<user>/LLVG/bin/llvg --mcp
```

Figures written to a path under `/mnt/c/...` land on the Windows drive.
