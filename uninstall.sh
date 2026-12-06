#!/bin/bash
set -e
sudo rm -rf /usr/share/ibus-moc /usr/share/ibus/component/moc.xml /usr/share/applications/ibus-moc-setup.desktop
ibus restart 2>/dev/null || true
echo "Đã gỡ bộ gõ Mộc. Cấu hình cá nhân vẫn còn ở ~/.config/ibus-moc (xoá tay nếu muốn)."
