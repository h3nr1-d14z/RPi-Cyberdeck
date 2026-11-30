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

**Quirk IP5306**: tự ngắt đầu ra khi tải kéo dài dưới ngưỡng ~45–70mA (chế độ tiết kiệm).
Load thường trực của Pi + màn đủ lớn nên hiếm gặp, nhưng khi đứng ở bootloader/U-Boot có thể
chạm ngưỡng → máy chết nguồn giữa boot. Giải pháp: module IP5306 có nút reset nhấn giữ để
"keep-alive", hoặc dùng biến thể IP5306 tắt auto-shutdown. Datasheet IP5306 nằm sẵn trong
mục Troubleshoot của repo Hackberry-Pi_Zero.

Nâng cấp sau (v2): 2×BL-5C song song đổi nóng như bản gốc, hoặc đo % pin qua I2C
(tham khảo: MAX17048 trong repo HackberryPiCM5).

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
  mode (cáp OTG thật cũng làm vậy). RPi OS mặc định dùng driver `dwc_otg` tự theo chân ID.
  Không thêm `dtoverlay=dwc2` (hay `dr_mode=peripheral`) — đó là cấu hình gadget mode.
- Cổng USB-A rảnh dùng cho USB tethering 4G/dongle — đúng use-case của bản gốc.
- Nếu bỏ hẳn cổng USB-A: hub vẫn cần thiết vì RP2040 phải vào cổng OTG; không có hub thì
  phải chọn một trong hai.
