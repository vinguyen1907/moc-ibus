#!/bin/bash
# Cài bộ gõ Mộc từ mã nguồn (cần quyền sudo)
set -e
cd "$(dirname "$0")"
PREFIX=/usr/share/ibus-moc
sudo apt-get install -y ibus python3-gi gir1.2-ibus-1.0 gir1.2-gtk-3.0 >/dev/null
sudo rm -rf "$PREFIX"
sudo install -d "$PREFIX/moc" "$PREFIX/icons"
sudo install -m 644 moc/*.py "$PREFIX/moc/"
sudo install -m 755 ibus-engine-moc moc-setup "$PREFIX/"
sudo install -m 644 data/icons/moc.svg "$PREFIX/icons/"
sudo install -m 644 data/moc.xml /usr/share/ibus/component/moc.xml
sudo install -m 644 data/ibus-moc-setup.desktop /usr/share/applications/
ibus restart 2>/dev/null || true
echo "Đã cài xong. Vào Settings → Keyboard → Input Sources → + → Vietnamese → Mộc (Tiếng Việt)."
