# GhostStrats Multi Tool - uConsole/Debian arm64 Interim Build (Unofficial)

> **Important attribution/disclaimer:** GhostStrats is the creator of the original GhostStrats Multi Tool. GhostStrats has mentioned interest in a Linux port, but **GhostStrats played no role in creating this repository and did not directly authorize, endorse, or participate in this unofficial repack**.

Runnable-folder build for ClockworkPi uConsole (Debian 12 bookworm, arm64), derived from the publicly released GhostStrats Linux Mint v0.3.0 package.

## Upstream Attribution

- GhostStrats Windows repo: https://github.com/GhostStratsProjects/GhostStrats-Multi-Tool---Windows-Desktop-APP
- GhostStrats Linux Mint package repo: https://github.com/GhostStratsProjects/GHOSTSTRATS-MULTI-TOOL---FOR-LINUX-
- This repo is **unofficial** and not affiliated with or endorsed by GhostStrats.

## What Works Now

- **GS OSINT** - local web workbench (`resources/GS_OSINT.html`)
- **GS Dark Web** - local privacy education workbench
- **GS Network View** - local Linux diagnostics (`ip`, `nmcli`, `ss`)
- Dashboard launcher (`launcher.py`, Python 3, loopback only)

## What Is Unavailable

Upstream Linux native binaries in v0.3.0 are **amd64-only**, and no Linux source repo was published. These are marked unavailable in this build:

GS DSR, GS Intel, GS Spectrum Scanner, GS Anti-Censorship, GS Survival, GS Local Chat, GS Crypto Lab.

## Run

```bash
cd ~/ghoststrats-multi-tool-uconsole-arm64
python3 launcher.py
# or
./run-uconsole.sh
```

Opens `http://127.0.0.1:<port>/` in your browser. Data/logs: `~/.local/share/ghoststrats-multi-tool/`.

## Remove

```bash
rm -rf ~/ghoststrats-multi-tool-uconsole-arm64
# optional data cleanup:
rm -rf ~/.local/share/ghoststrats-multi-tool
```

## To Make a Full arm64/uConsole Build

Requires GhostStrats Linux source or official arm64 binaries. With source, rebuild Go tools:

```bash
GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build ...
```

Then repackage as `Architecture: arm64` and test on CM4/A06 uConsole.

## Caution

- Unofficial interim repack; not an official GhostStrats release.
- Use only on systems/networks you own or are authorized to assess.
- Review upstream licensing/terms before redistribution.
