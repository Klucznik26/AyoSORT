#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
ROOT="$PWD"
PYTHON="${PYTHON:-/usr/bin/python3}"
APPIMAGETOOL="${APPIMAGETOOL:-$ROOT/../AyoMONITOR/.build-tools/appimagetool-x86_64.AppImage}"
[[ "$(uname -m)" == x86_64 ]] || { echo "x86_64 required" >&2; exit 1; }
"$PYTHON" -c 'import PySide6.QtQuickWidgets, PyInstaller, PIL'
[[ -x "$APPIMAGETOOL" ]] || { echo "Missing executable: $APPIMAGETOOL" >&2; exit 1; }
VERSION="$("$PYTHON" -c 'from core.sort_version import APP_VERSION; print(APP_VERSION)')"
QSB="${QSB:-}"
if [[ -z "$QSB" ]]; then
    for candidate in /usr/lib64/qt6/bin/qsb /usr/lib/qt6/bin/qsb; do
        if [[ -x "$candidate" ]]; then QSB="$candidate"; break; fi
    done
fi
if [[ -z "$QSB" ]]; then QSB="$(command -v pyside6-qsb || command -v qsb || true)"; fi
[[ -n "$QSB" ]] || { echo "Missing Qt shader compiler" >&2; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
SHADER="$WORK/heat_steel.frag.qsb"
"$QSB" --glsl "300 es,330" --hlsl 50 --msl 12 -o "$SHADER" "gui/qml/heat_steel.frag"
"$PYTHON" -m PyInstaller --noconfirm --clean --onedir --name "AyoSORT" \
    --distpath "$WORK/dist" --workpath "$WORK/build" --specpath "$WORK" \
    --paths "$ROOT" --hidden-import PySide6.QtQuickWidgets --hidden-import PySide6.QtQml \
    --hidden-import PySide6.QtSvg --add-data "$ROOT/assets:assets" --add-data "$ROOT/i18n:i18n" \
    --add-data "$ROOT/gui/qml:gui/qml" --add-data "$SHADER:gui/qml" "$ROOT/AyoSort.py"
APPDIR="$WORK/AppDir"
mkdir -p "$APPDIR/usr/bin" "$ROOT/dist"
cp -a "$WORK/dist/AyoSORT/." "$APPDIR/usr/bin/"
cp "$ROOT/assets/ASORT.png" "$APPDIR/AyoSORT.png"
ln -s "AyoSORT.png" "$APPDIR/.DirIcon"
cat > "$APPDIR/AyoSORT.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=AyoSORT
Exec=AyoSORT
Icon=AyoSORT
Categories=Graphics;
Terminal=false
DESKTOP
cat > "$APPDIR/AppRun" <<'RUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/AyoSORT" "$@"
RUN
chmod +x "$APPDIR/AppRun"
OUT="$ROOT/dist/AyoSORT-$VERSION-x86_64.AppImage"
ARCH=x86_64 "$APPIMAGETOOL" --appimage-extract-and-run "$APPDIR" "$WORK/output.AppImage"
chmod +x "$WORK/output.AppImage"
mv -f "$WORK/output.AppImage" "$OUT"
echo "Built $OUT"
