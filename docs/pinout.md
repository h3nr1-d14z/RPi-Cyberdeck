# Pinout và carrier pogo pin

## Pi Zero 2 W — phân bổ GPIO (BCM)

Nguồn chân: overlay `vc4-kms-dpi-hyperpixel4sq` trong kernel Raspberry Pi
([vc4-kms-dpi-hyperpixel.dtsi](https://github.com/raspberrypi/linux/blob/rpi-6.6.y/arch/arm/boot/dts/overlays/vc4-kms-dpi-hyperpixel.dtsi)).

| GPIO (BCM) | Chức năng | Ghi chú |
|---|---|---|
| 0–21 | DPI bus (mode `dpi_18bit_cpadhi_gpio0`) | data + sync + pixel clock tới panel ST7701 |
| 18, 26, 27 | SPI bit-bang init panel | ST7701 cần chuỗi lệnh init qua SPI trước khi DPI chạy |
| 19 | Backlight (`gpio-backlight`) | on/off; muốn dim mượt → fork overlay sang `pwm-backlight` |
| 10, 11 | I2C bit-bang (`i2c-gpio`) | Stemma I2C mở rộng |
| 22, 23 | Tự do | nút power mềm / cảm biến ánh sáng |
| 24, 25 | Không dùng | chủ động không đưa lên pogo |

Bàn phím + trackpad **không dùng GPIO nào của Pi** — chúng là USB HID combo phía sau hub.

## Carrier pogo — đặt theo PAD VẬT LÝ, không phải số GPIO

**BCM GPIO ≠ pad vật lý**: GPIO0 nằm ở pad 27, GPIO1 ở pad 28... theo header chuẩn Pi. 32
pogo của carrier (`POGO1`, pin num = số pad vật lý 1–40):

| Pad | Net | Pad | Net | Pad | Net | Pad | Net |
|---|---|---|---|---|---|---|---|
| 1 | +3V3 | 10 | GPIO15 | 21 | GPIO9 | 32 | GPIO12 |
| 2 | +5V | 11 | GPIO17 | 23 | GPIO11 | 33 | GPIO13 |
| 3 | GPIO2 | 12 | GPIO18 | 24 | GPIO8 | 35 | GPIO19 |
| 4 | +5V | 13 | GPIO27 | 26 | GPIO7 | 36 | GPIO16 |
| 5 | GPIO3 | 14 | GND | 27 | GPIO0 | 37 | GPIO26 |
| 6 | GND | 15 | GPIO22 | 28 | GPIO1 | 38 | GPIO20 |
| 7 | GPIO4 | 16 | GPIO23 | 29 | GPIO5 | 40 | GPIO21 |
| 8 | GPIO14 | 19 | GPIO10 | 31 | GPIO6 | — | — |

Pad bỏ trống: 17 (3V3 dự phòng), 18 (GPIO24), 20/22 (GND/GPIO25), 25/30/34/39 (GND), 34... —
chỉ đặt pogo vào đúng 32 pad trong bảng, các pad còn lại bỏ qua.

## Hình học carrier (nguồn: template uHAT MIT + mechanical drawing Pi Zero)

- **Lỗ mount M2.5** (drill Ø2.7mm): 2 lỗ trên carrier thẳng hàng 2 lỗ của Pi — **cách nhau
  58mm**, hàng lỗ cách mép board Pi 3.5mm. Carrier bắt vào Pi bằng 2 lỗ này + spacer/ốc →
  pogo áp lên pads với lực ổn định.
- **Grid pad**: pitch 2.54 × 2.54mm, dài 48.26mm (20 cột × 2 hàng), căn giữa theo chiều dài
  board.
- Vị trí grid so với **tâm lỗ mount trái**: pad đầu (pin 1) ở **(+4.87mm, +1.27mm)**; hàng
  thứ hai ở **+3.81mm**; các cột tiếp theo mỗi bước **+2.54mm theo X**.
- DPI chiếm 22 tín hiệu nằm rải rác trên cả 2 hàng (xem bảng) → dây chạy chéo nhiều. Khuyến
  nghị đặt hàng carrier **4 lớp** (JLCPCB chênh ~$2–3) để route DPI + ground plane liền mạch.

## Pogo pin P75-B1 (đã xác minh datasheet/listing)

- Thân Ø1.02mm, đầu nhọn (spear) Ø0.74mm, dài ~15.85–16.5mm, rated **3A/pin**.
- Footprint: pad tròn Ø1.5mm + lỗ Ø1.0mm (cắm thẳng, hàn cố định); pitch 2.54 đủ thoáng cho
  thân Ø1.02.
- Travel thay đổi theo variant (B1/J1/Q1/G1...) — kiểm tra datasheet nhà cung cấp khi mua;
  dùng ở working travel ≤ 2mm. Mua dư 10–15%.

## Cơ khí là 80% độ tin cậy

- Carrier phải ép bằng spacers + ốc vào vỏ, không treo trên pogo.
- 5V/GND đi 2–3 pogo riêng; tổng tải ~0.4–0.6A.
- **DPI ~37MHz qua điểm tiếp xúc lò xo là rủi ro số 1.** Nếu màn nhiễu/sọc:
  1. Kiểm tra áp lực cơ khí, làm sạch pads (isopropyl).
  2. Đổi đầu pogo nhọn → chóp tròn, travel ngắn hơn.
  3. Fallback: **hammer header** (ép bằng kìm, không cần mỏ hàn) — giữ footprint header trên
     carrier để có 2 phương án lắp.
  4. Fallback cuối: hàn hẳn header male lên Pi.

Nguồn: IP5306 5V → JPWR → 2 pogo 5V (pad 2/4) + 3 pogo GND (pad 6/9/14). Hub upstream nối
data-only vào cổng OTG micro-USB của Pi — xem [power.md](power.md).
