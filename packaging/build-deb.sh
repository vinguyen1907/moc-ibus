#!/bin/bash
# Tạo gói .deb: bash packaging/build-deb.sh  ->  dist/ibus-moc_<ver>_all.deb
set -e
cd "$(dirname "$0")/.."
VER=0.1.0
B=$(mktemp -d)
install -d "$B/DEBIAN" "$B/usr/share/ibus-moc/moc" "$B/usr/share/ibus-moc/icons" \
           "$B/usr/share/ibus/component" "$B/usr/share/applications"
install -m 644 moc/*.py "$B/usr/share/ibus-moc/moc/"
install -m 755 ibus-engine-moc moc-setup "$B/usr/share/ibus-moc/"
install -m 644 data/icons/moc.svg "$B/usr/share/ibus-moc/icons/"
install -m 644 data/moc.xml "$B/usr/share/ibus/component/"
install -m 644 data/ibus-moc-setup.desktop "$B/usr/share/applications/"
cat > "$B/DEBIAN/control" <<CTL
Package: ibus-moc
Version: $VER
Section: utils
Priority: optional
Architecture: all
Depends: ibus, python3, python3-gi, gir1.2-ibus-1.0, gir1.2-gtk-3.0
Maintainer: Moc <moc@localhost>
Description: Mộc - bộ gõ tiếng Việt cho IBus
 Telex/VNI, gõ dấu tự do, đặt dấu đúng chính tả, tự khôi phục từ
 tiếng Anh và gõ tắt (text replacement) giống macOS.
CTL
mkdir -p dist
dpkg-deb --root-owner-group --build "$B" "dist/ibus-moc_${VER}_all.deb"
rm -rf "$B"
