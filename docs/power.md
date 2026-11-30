# Nguồn và đường USB

## Nguồn: IP5306 + BL-5C

| Chi tiết | Giá trị |
|---|---|
| Chip | IP5306 (boost 5V, tối đa ~2.1–2.4A tùy datasheet — thiết kế tính ≤2A; sạc Li-ion ~1A qua USB-C; 4 đèn LED % pin) |
| Pin | Nokia BL-5C, 3.7V ~1020–1200mAh, ~$3–4/viên, mua khắp nơi ở VN |
| Thời lượng | ~3.5h desktop / ~5h CLI (số đo của HackberryPi, cấu hình tương đương) |
| Sạc đầy | ~2–3h |

Đường 5V: IP5306 → 2 pogo 5V (pad 2/4) + 3 pogo GND (pad 6/9/14) của header Pi. Đi qua GPIO 5V là **bỏ qua
polyfuse on-board của Pi** — chấp nhận được vì IP5306 tự có bảo vệ quá dòng, tổng tải
~0.4–0.6A << 2A capability.

**Quirk IP5306**: tự ngắt đầu ra khi tải < ~45mA kéo dài ~32s (datasheet v1.01). IP5306 thường
không có chân tắt tính năng này; chỉ bản IP5306-I2C (địa chỉ 0x75) tắt được qua thanh ghi
và phải ghi lại mỗi lần bật.
Load thường trực của Pi + màn đủ lớn nên hiếm gặp, nhưng khi đứng ở bootloader/U-Boot có thể
chạm ngưỡng → máy chết nguồn giữa boot. Giải pháp: module IP5306 có nút reset nhấn giữ để
"keep-alive", hoặc dùng biến thể IP5306 tắt auto-shutdown. Datasheet IP5306 nằm sẵn trong
mục Troubleshoot của repo Hackberry-Pi_Zero.

Nâng cấp sau (v2): 2×BL-5C song song đổi nóng như bản gốc, hoặc đo % pin qua I2C
(tham khảo: MAX17048 trong repo HackberryPiCM5).

## Ngân sách dòng từ 5V (ước tính)

| Tải | Dòng |
|---|---|
| Pi Zero 2 W | ~100–280mA idle, ~500–600mA full tải (số đo CNX/Jeff Geerling/Tom's HW khác nhau) |
| Backlight panel (boost, 0.56W / ~85%) | ~130mA |
| VCI panel (LDO ME6211) | ≤65mA |
| RP2040 + trackpad + LED phím (qua hub) | ~30–60mA |
| **Tổng** | ~0.35–0.9A — dư xa giới hạn ~2A của IP5306, và luôn > 45mA nên không tự ngắt khi đang chạy |

RP2040-Zero: chân 5V của module nối thẳng VBUS USB-C (không diode, theo FAQ Waveshare) —
PCB phím để **VSYS/5V trống**, module lấy nguồn qua cáp USB từ hub; không được cấp ngược
5V vào chân này khi đang cắm USB.

## Đường USB

Pi Zero 2 W chỉ có 1 cổng USB (micro-USB, OTG). Phân vai:

```
IP5306 ──5V──► Pi (pogo GPIO 5V/GND)          [power]
Hub SL2.1A upstream ──data──► Pi OTG micro-USB [data]
Hub 2 cổng: RP2040 (HID combo) + 1 cổng USB-A rảnh
```

- **Hub upstream nối data-only vào OTG**: dùng breakout micro-USB male ($0.5), VBUS để trống
  hoặc qua diode — tránh backfeed 5V ngược về IP5306 khi Pi đang chạy từ pin.
- **Nối chân ID của breakout micro-USB xuống GND** — đây là cách Pi nhận biết phải vào host
  mode (cáp OTG thật cũng làm vậy). Zero 2 W mặc định dùng driver `dwc_otg` (theo device
  tree rpi-6.6.y; chỉ Pi Zero đời đầu mặc định dwc2) — tự theo chân ID, không cần sửa
  config. Nếu đã bật `dtoverlay=dwc2` thì phải dùng `dtoverlay=dwc2,dr_mode=host`; đừng để
  `dr_mode=peripheral`/gadget.
- Cổng USB-A rảnh dùng cho USB tethering 4G/dongle — đúng use-case của bản gốc.
- Nếu bỏ hẳn cổng USB-A: hub vẫn cần thiết vì RP2040 phải vào cổng OTG; không có hub thì
  phải chọn một trong hai.
