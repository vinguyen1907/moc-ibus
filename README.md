# Mộc – bộ gõ tiếng Việt cho Linux (IBus)

Bộ gõ tiếng Việt cho Ubuntu/GNOME (IBus), cách gõ giống macOS và Unikey:

- **Telex** (mặc định) và **VNI**
- **Gõ dấu tự do:** `tieengs`, `tieesng` và `tiengse` đều ra **tiếng**; `nguoiwf` ra **người**; `duongw` ra **dương**
- **Tự đặt dấu đúng chính tả** và tự dời dấu khi gõ thêm chữ: `hoaf` + `n` ra **hoàn**. Xử lý đúng qu/gi, ươ/uơ (người, thuở)
- **Đặt dấu kiểu cũ** (hòa, thúy, khỏe). Đổi được sang kiểu mới (hoà, thuý, khoẻ)
- **Gõ phím dấu hai lần để huỷ dấu:** `ss` ra s, `aaa` ra aa, `ww` ra w
- **Tự khôi phục từ tiếng Anh:** gõ `windows`, `expression`, `google` sẽ được giữ nguyên
- **Gõ tắt** (giống Text Replacement của macOS): gõ `vn` rồi dấu cách, Enter hoặc Tab ra **Việt Nam**
  - Tự viết hoa theo từ tắt: `Vn` ra Việt Nam, `VN` ra VIỆT NAM
  - Vẫn thay khi có dấu câu: `vn,` ra Việt Nam,
- **Chữ đang gõ nằm ở dạng gạch chân (preedit)**, không dùng cách "xoá rồi gõ lại", nên không bị nhảy chữ hay nhân đôi chữ trong Chrome, Firefox, VS Code, Slack hay terminal

## Cài đặt

Cách 1, dùng gói `.deb`:

```bash
sudo apt install ./dist/ibus-moc_0.1.0_all.deb
```

```bash
ibus restart
```

Cách 2, cài từ mã nguồn:

```bash
./install.sh
```

Sau đó thêm bộ gõ:

1. Vào **Settings → Keyboard → Input Sources → +**.
2. Chọn **Vietnamese → Mộc (Tiếng Việt)**. Nếu chưa thấy, đăng xuất rồi đăng nhập lại.
3. Chuyển giữa tiếng Việt và tiếng Anh bằng **Super+Space**.
4. Nên gỡ Bamboo khỏi danh sách Input Sources để khỏi nhầm.

## Cấu hình

- **Menu bộ gõ** trên thanh trên cùng (biểu tượng `Vi`): đổi Telex/VNI, kiểu đặt dấu, bật/tắt khôi phục từ tiếng Anh, bật/tắt gõ tắt, gạch chân.
- **Ứng dụng "Cài đặt bộ gõ Mộc"**: mở từ menu bộ gõ hoặc từ danh sách ứng dụng.
  - Thẻ **Chung**: các tuỳ chọn ở trên.
  - Thẻ **Gõ tắt**: thêm, sửa, xoá từ tắt. Nhấn đúp để sửa, dùng `\n` để xuống dòng.
- **File cấu hình**: `~/.config/ibus-moc/config.json` và `~/.config/ibus-moc/macros.txt`.
  - `macros.txt` mỗi dòng gồm `từ_tắt<Tab>nội dung`, sửa tay được.
  - Bộ gõ tự nạp lại khi file thay đổi.

Gõ tắt có sẵn:

| Từ tắt | Thay bằng |
|---|---|
| vn | Việt Nam |
| hn | Hà Nội |
| hcm | Hồ Chí Minh |
| tphcm | Thành phố Hồ Chí Minh |
| sg | Sài Gòn |
| ko | không |
| dc | được |
| vs | với |
| ng | người |
| nc | nước |
| bt | bình thường |
| cty | công ty |
| kh | khách hàng |
| cn | chủ nhật |
| tks | cảm ơn |

## Gỡ cài đặt

```bash
sudo apt remove ibus-moc
```

Nếu cài bằng `install.sh` thì chạy:

```bash
./uninstall.sh
```

## Gỡ lỗi

Chạy engine bằng tay để xem log:

```bash
ibus restart
```

```bash
MOC_DEBUG=1 /usr/share/ibus-moc/ibus-engine-moc
```

Chạy kiểm thử:

```bash
python3 -m unittest tests.test_core
```
