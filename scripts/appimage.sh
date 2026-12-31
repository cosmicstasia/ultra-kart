#!/usr/bin/env bash
# Pack a built game into an AppImage, with the .zsync file that update tools want beside it.
#   scripts/appimage.sh BINARY OUT_DIR
set -euo pipefail
binary=$(realpath "$1") out=$(realpath "$2")
cd "$(dirname "$0")/.."
name=Ultra-Kart-x86_64.AppImage # src/update.rs looks for this one
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Fixed versions, checked against what they were when chosen
fetch() {
  curl -sfL --retry 3 -o "$work/$1" "https://github.com/AppImage/$2"
  echo "$3  $work/$1" | sha256sum -c --quiet
}
fetch tool appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0
fetch runtime type2-runtime/releases/download/20251108/runtime-x86_64 2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d
chmod +x "$work/tool"

app=$work/AppDir
install -Dm755 "$binary" "$app/usr/bin/ultra-kart"
install -Dm644 -t "$app/usr/share/doc/ultra-kart" README.md LICENSE CREDITS.md THIRD-PARTY.txt src/fonts/OFL*.txt
install -Dm644 assets/icon.png "$app/usr/share/icons/hicolor/512x512/apps/ultra-kart.png"
install -Dm644 /dev/stdin "$app/usr/share/applications/ultra-kart.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Ultra Kart
GenericName=Kart racer
Comment=Race free software mascots over 32 tracks
Exec=ultra-kart
Icon=ultra-kart
Terminal=false
Categories=Game;ArcadeGame;
Keywords=kart;racing;
StartupWMClass=ultra-kart
PrefersNonDefaultGPU=true
DESKTOP
ln -s usr/bin/ultra-kart "$app/AppRun"
ln -s usr/share/applications/ultra-kart.desktop usr/share/icons/hicolor/512x512/apps/ultra-kart.png "$app/"
ln -s ultra-kart.png "$app/.DirIcon"

# Until 1.0 every release is a pre-release, which "latest" would pass over
case $(sed -n 's/^version = "\(.*\)"/\1/p' Cargo.toml | head -1) in 0.*) which=latest-all ;; *) which=latest ;; esac
# Unpacks AppImages to run them, which needs no FUSE. They leave that behind, so it goes in here
export APPIMAGE_EXTRACT_AND_RUN=1 TMPDIR=$work
cd "$work"
ARCH=x86_64 ./tool --no-appstream --comp zstd --runtime-file runtime \
  -u "gh-releases-zsync|cosmicstasia|ultra-kart|$which|$name.zsync" AppDir "$name"
install -m755 "$name" "$out/"
install -m644 "$name.zsync" "$out/"
"$out/$name" --version
echo "Built $out/$name"
