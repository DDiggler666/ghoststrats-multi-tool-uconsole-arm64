# GhostStrats Multi Tool - uConsole/Debian arm64 interim build

Runnable-folder build for ClockworkPi uConsole (Debian 12 bookworm, arm64), derived from GhostStrats Linux Mint v0.3.0 package.

## What works now
- **GS OSINT** - local web workbench (`resources/GS_OSINT.html`)
- **GS Dark Web** - local privacy education workbench
- **GS Network View** - local Linux diagnostics (`ip`, `nmcli`, `ss`)
- Dashboard launcher (`launcher.py`, Python 3, loopback only)

## What is unavailable
Upstream Linux native binaries in v0.3.0 are **amd64-only** and no Linux source repo was published. These are marked unavailable in this build:
GS DSR, GS Intel, GS Spectrum Scanner, GS Anti-Censorship, GS Survival, GS Local Chat, GS Crypto Lab.

## Run
```bash
cd ~/ghoststrats-multi-tool-uconsole
python3 launcher.py
```
Opens `http://127.0.0.1:<port>/` in your browser. Data/logs: `~/.local/share/ghoststrats-multi-tool/`.

## Remove
```bash
rm -rf ~/ghoststrats-multi-tool-uconsole
# optional data cleanup:
rm -rf ~/.local/share/ghoststrats-multi-tool
```

## To make a full arm64/uConsole build
Need GhostStrats Linux source or official arm64 binaries. Rebuild Go tools with:
```bash
GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build ...
```
Then repackage deb as `Architecture: arm64` and test on CM4/A06 uConsole.

## Provenance / caution
- Upstream: GhostStratsProjects (Windows app repo + Linux Mint deb-only repo).
- This is an unofficial interim compatibility repack, not an official GhostStrats release.
- Only run on systems/networks you own or are authorized to assess.
