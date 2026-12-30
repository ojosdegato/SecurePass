#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
base=$root/usr/share
doc=$base/doc/securepass
install -Dm644 packaging/debian/control "$root/DEBIAN/control"
install -Dm644 packaging/debian/securepass.desktop "$base/applications/securepass.desktop"
install -Dm644 securepass/resources/icon.png "$base/icons/hicolor/128x128/apps/securepass.png"
install -Dm755 securepass.py "$root/usr/bin/securepass"
sed -i '1c#!/usr/bin/python3 -I\nimport sys\nsys.path.insert(0, "/usr/share/securepass")' "$root/usr/bin/securepass"
find securepass -type f \( -name '*.py' -o -name '*.png' \) -exec install -Dm644 '{}' "$base/securepass/{}" \;
mkdir -p "$doc"
mkdir -p "$base/man/man1"
gzip -9nc packaging/debian/securepass.1 >"$base/man/man1/securepass.1.gz"
cp README.md SECURITY.md "$doc"
install -Dm644 docs/pruebas-x11.md "$doc/docs/pruebas-x11.md"
install -Dm644 docs/debian-estable.md "$doc/docs/debian-estable.md"
printf 'Copyright: 2026 Javier Cachón Garrido\nLicense: GPL-3\nSee /usr/share/common-licenses/GPL-3\n' >"$doc/copyright"
gzip -9nc packaging/debian/changelog >"$doc/changelog.Debian.gz"
chmod 755 "$root"
deb=securepass_2.0.0-1_all.deb
dpkg-deb --root-owner-group --build "$root" "dist/$deb"
tar --exclude='__pycache__' --transform='s,^,securepass-2.0.0/,' -czf dist/securepass-2.0.0.tar.gz securepass securepass.py packaging tests docs *.md LICENSE icon.png pyproject.toml .gitignore
cd dist
sha256sum "$deb" securepass-2.0.0.tar.gz > SHA256SUMS
lintian "$deb"
