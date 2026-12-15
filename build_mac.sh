#!/usr/bin/env bash
# Build dist/WaterApp.app (macOS app bundle) and zip it for distribution.
# Usage: bash build_mac.sh   (optional: PYTHON=/path/to/python3.12)
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
"$PY" assets/make_icon.py
"$PY" -m PyInstaller --noconfirm --clean --windowed --name WaterApp \
    --osx-bundle-identifier com.waterapp.reminder \
    --icon assets/app.icns \
    --add-data "assets/tray.png:assets" \
    --hidden-import AppKit --hidden-import Foundation --hidden-import objc \
    --exclude-module tray_win \
    --exclude-module win32api --exclude-module win32con --exclude-module win32event \
    --exclude-module win32gui --exclude-module win32ui --exclude-module winreg \
    --exclude-module winsound \
    main.py

# Ad-hoc signature: required for Apple Silicon and enough for local use.
codesign --force --deep --sign - dist/WaterApp.app

case "$(uname -m)" in
    arm64) arch=arm64 ;;
    x86_64) arch=x64 ;;
    *) arch="$(uname -m)" ;;
esac
ditto -c -k --sequesterRsrc --keepParent dist/WaterApp.app "dist/WaterApp-macOS-${arch}.zip"
echo "Built: dist/WaterApp-macOS-${arch}.zip"
