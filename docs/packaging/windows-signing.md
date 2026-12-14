# Windows Code Signing

For Windows distribution:

1. Sign both `src-tauri/resources/python-engine/winnow-engine.exe` (and bundled FFmpeg binaries) and the final NSIS/MSI installer produced by `pnpm tauri build`.
2. Use `signtool.exe` with an EV or Azure Trusted Signing certificate and RFC 3161 timestamp server so SmartScreen trusts the desktop installer and sidecar child process.
