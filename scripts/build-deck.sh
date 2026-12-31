#!/usr/bin/env bash
# Build for Steam Deck and Linux into dist/: an AppImage, and a folder with the same game in it.
# Compiled inside Debian 12 because a binary built on a newer distro would
# need a newer glibc than SteamOS ships.
set -euo pipefail
cd "$(dirname "$0")/.."
engine=$(command -v podman || command -v docker)
mkdir -p target/deck target/deck-cargo dist/ultra-kart
"$engine" run --rm --security-opt label=disable \
  -v "$PWD":/src -v "$PWD/target/deck":/target -v "$PWD/target/deck-cargo":/usr/local/cargo/registry \
  -w /src -e CARGO_TARGET_DIR=/target docker.io/library/rust:1.99-bookworm bash -euc '
    apt-get update -qq
    apt-get install -y -qq pkg-config libasound2-dev libudev-dev libwayland-dev libxkbcommon-dev >/dev/null
    cargo build --release --locked
    scripts/appimage.sh /target/release/ultra-kart dist'
install -m755 target/deck/release/ultra-kart dist/ultra-kart/ultra-kart
cp README.md LICENSE CREDITS.md THIRD-PARTY.txt src/fonts/OFL*.txt assets/icon.png dist/ultra-kart/
tar -C dist -czf dist/ultra-kart-steamdeck.tar.gz ultra-kart
echo "Built dist/ultra-kart-steamdeck.tar.gz"
objdump -T dist/ultra-kart/ultra-kart | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
