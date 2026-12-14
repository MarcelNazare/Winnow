# macOS Code Signing & Notarization

For macOS distribution:

1. Sign all bundled binaries (`winnow-engine`, shared `.dylib` files, `ffmpeg`, `ffprobe`) with Developer ID Application and `--options runtime` before bundling `.app` / `.dmg`.
2. Submit the signed `.dmg` via `xcrun notarytool submit --wait` and staple with `xcrun stapler staple`.
3. See `scripts/sign-macos.sh` for release automation hooks.
