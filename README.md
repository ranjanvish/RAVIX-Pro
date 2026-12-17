# RAVIX Pro for Windows x64

[Download the Windows installer ZIP](https://github.com/ranjanvish/RAVIX-Pro/releases/latest/download/RAVIX-Pro-Windows.zip) · [Checksums and releases](https://github.com/ranjanvish/RAVIX-Pro/releases)

## Install
1. Download the release ZIP and compare its SHA-256 with SHA256SUMS.txt. Extract the entire archive to a new local folder. Review the unsigned scripts. Windows may require unblocking the verified ZIP in Properties before extraction.
2. Run Setup.cmd from the extracted folder. It installs under the current user's LocalAppData Programs directory, creates shortcuts and a Premiere CEP junction, then starts the desktop. Requires Windows WebView2 and .NET Framework. Close active jobs before upgrading.
3. In Chrome or Edge enable developer mode and Load unpacked from the **installed** connectors/flow and connectors/speech folders. Sign in to Google Flow and AI Studio. Use only one copy per browser profile. For Studio open Window > Extensions in a compatible Premiere Pro installation supporting unsigned CEP panels.
4. For local stdio MCP use the paths in mcp-config.example.json, replacing %USERPROFILE% with the absolute user directory. Optional Integrate.ps1 registers uninstall and Codex settings. Check each tool's guide and status before use. A paid generation or edit requires explicit user intent. Inspect results before any retry.

The local hub listens on 127.0.0.1 ports 17941 and 17942 and can remain active after closing the desktop. Only use on a trusted computer with trusted agents, extensions and panels. Never forward these ports. Jobs, prompts and media can persist in LocalAppData/RAVIX Pro. Run the installed Uninstall.ps1 to remove the app. Remove unpacked extensions and agent configuration separately. User data is retained.

## Source and build
The release includes the runtime, WebView2 libraries, executables, source and notices. To rebuild, overlay this source on the extracted release in a separate build folder and run Rebuild.ps1. Private signing material, local history and user settings are excluded.

## Independent packages
[Google Flow](https://github.com/ranjanvish/RAVIX-Flow) · [Google AI Studio Speech](https://github.com/ranjanvish/ravix-speech) · [Premiere Studio](https://github.com/ranjanvish/RAVIX-Studio)

These use separate MCP servers and do not need the Pro desktop. A repository URL alone cannot access a signed-in browser or a local Premiere project.
