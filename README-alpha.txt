GHOSTSTRATS MULTI TOOL - LINUX MINT SIMPLE DASHBOARD (0.3.0 TEST)
================================================================

Install:
  Double-click the .deb on Linux Mint, or run:
  sudo apt install ./ghoststrats-multi-tool-linux-mint-simple_0.3.0_amd64.deb

Open:
  Applications Menu > GhostStrats Multi Tool
  or run: ghoststrats-multi-tool

Uninstall:
  sudo apt remove ghoststrats-multi-tool

WHAT IS INCLUDED
  GS DSR                Native Linux build; import support may differ from Windows.
  GS Intel              Native Linux build of on-demand intelligence dashboard.
  GS OSINT              Local web workbench; some lookups need internet.
  GS Spectrum Scanner   Linux-adapted Wi-Fi discovery, limited BlueZ Bluetooth.
  GS Anti-Censorship    Linux build, but Windows-specific integrations unavailable.
  GS Survival           Native Linux build with offline reference materials.
  GS Dark Web           Local privacy education workbench.
  GS Local Chat         Native Linux build; chat with other GS Local Chat users on LAN.
  GS Crypto Lab         Native Linux build of cryptographic learning tools.
  GS Network View       Linux replacement using ip, nmcli and ss commands.

NOT INCLUDED
  GS Script Editor, HID/GS Script Builder, standalone Windows EXE builder,
  GS BlackOut, GS NullOut, ransomware simulation, BSOD simulator.

NOTES
- This is an ALPHA TEST build. Linux-specific behaviors vary by hardware and
  installed system programs. Wi-Fi scanning needs NetworkManager; Bluetooth
  discovery depends on BlueZ/adapter support. Network View relies on ip,
  nmcli and ss, and shows a helpful unavailable message when missing.
- Launcher dashboard is bound to 127.0.0.1 only and is not a LAN service.
- GS Local Chat is separately designed for communication with computers
  running GS Local Chat over a reachable local network. It is not end-to-end
  encrypted. Use the app only on networks and systems you are authorized to use.
- Dashboard launcher data and tool logs are stored under:
  ~/.local/share/ghoststrats-multi-tool/
- Privacy education pages use local browser storage for their favorites.
- Installing over a previous 0.1.x/0.2.x release replaces that dashboard.
  It does not remove preexisting local user data.
- No full desktop/GUI validation on a Linux Mint machine has been performed.
