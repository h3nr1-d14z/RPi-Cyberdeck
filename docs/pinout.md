# Pinout và carrier pogo pin

## Pi Zero 2 W — phân bổ GPIO (BCM)

Nguồn chân (đã đối chiếu source kernel rpi-6.6.y):
[vc4-kms-dpi-hyperpixel.dtsi](https://github.com/raspberrypi/linux/blob/rpi-6.6.y/arch/arm/boot/dts/overlays/vc4-kms-dpi-hyperpixel.dtsi)
dùng pinctrl `dpi_18bit_cpadhi_gpio0`, định nghĩa trong
[broadcom/bcm270x.dtsi](https://github.com/raspberrypi/linux/blob/rpi-6.6.y/arch/arm/boot/dts/broadcom/bcm270x.dtsi):
`brcm,pins = <0..9 12..17 20..25>` (ALT2).

| GPIO (BCM) | Chức năng | Ghi chú |
|---|---|---|
| 0–9, 12–17, 20–25 | DPI bus (22 chân, mode `dpi_18bit_cpadhi_gpio0`) | 0 PCLK, 1 DE, 2 VSYNC, 3 HSYNC; data D0–5 / D8–13 / D16–21 (RGB666, padding bit cao) |
| 18, 26, 27 | SPI bit-bang init panel | CS 18, MOSI 26, SCK 27 — ST7701 cần chuỗi lệnh init qua SPI trước khi DPI chạy |
| 19 | Backlight (`gpio-backlight`) | on/off; muốn dim mượt → fork overlay sang `pwm-backlight` |
| 10, 11 | I2C bit-bang (`i2c-gpio`) | SDA 10, SCL 11 — Stemma I2C mở rộng (bản gốc dùng cho touch) |

**Overlay dùng hết GPIO0–27 — không còn GPIO rảnh.** (Bản trước của tài liệu này ghi sai
"DPI = GPIO0–21, 22/23 rảnh, 24/25 bỏ" → sẽ mất 4 bit data D18–D21.) Nút power mềm /
cảm biến phải đi qua I2C (GPIO10/11) hoặc qua RP2040.

Bàn phím + trackpad **không dùng GPIO nào của Pi** — chúng là USB HID combo phía sau hub.

## Carrier pogo — đặt theo PAD VẬT LÝ, không phải số GPIO

**BCM GPIO ≠ pad vật lý**: GPIO0 nằm ở pad 27, GPIO1 ở pad 28... theo header chuẩn Pi. 34
pogo của carrier (`POGO1`, pin num = số pad vật lý 1–40) = 28 tín hiệu GPIO0–27 + 6 nguồn.
Bảng sinh từ `BCM2PAD`/`CARRIER_BCM`/`CARRIER_POWER` trong `tools/gen_pcb.py`:

| Pad | Net | Chức năng | Pad | Net | Chức năng |
|---|---|---|---|---|---|
| 1 | +3V3 | nguồn | 19 | GPIO10 | I2C SDA |
| 2 | +5V | nguồn | 21 | GPIO9 | DPI D5 |
| 3 | GPIO2 | DPI VSYNC | 22 | GPIO25 | DPI D21 |
| 4 | +5V | nguồn | 23 | GPIO11 | I2C SCL |
| 5 | GPIO3 | DPI HSYNC | 24 | GPIO8 | DPI D4 |
| 6 | GND | nguồn | 26 | GPIO7 | DPI D3 |
| 7 | GPIO4 | DPI D0 | 27 | GPIO0 | DPI PCLK |
| 8 | GPIO14 | DPI D10 | 28 | GPIO1 | DPI DE |
| 9 | GND | nguồn | 29 | GPIO5 | DPI D1 |
| 10 | GPIO15 | DPI D11 | 31 | GPIO6 | DPI D2 |
| 11 | GPIO17 | DPI D13 | 32 | GPIO12 | DPI D8 |
| 12 | GPIO18 | SPI CS | 33 | GPIO13 | DPI D9 |
| 13 | GPIO27 | SPI SCK | 35 | GPIO19 | Backlight |
| 14 | GND | nguồn | 36 | GPIO16 | DPI D12 |
| 15 | GPIO22 | DPI D18 | 37 | GPIO26 | SPI MOSI |
| 16 | GPIO23 | DPI D19 | 38 | GPIO20 | DPI D16 |
| 18 | GPIO24 | DPI D20 | 40 | GPIO21 | DPI D17 |

Pad bỏ trống (6): 17 (3V3 thứ hai), 20/25/30/34/39 (GND phụ). Chỉ đặt pogo vào 34 pad
trong bảng.

> ⚠️ **Carrier chưa có connector panel.** Các net DPI/SPI/backlight hiện mới chỉ dừng ở pogo
> (`gen_pcb.py` in cảnh báo "net chỉ có 1 node", ERC báo `isolated_pin_label`). Cần pinout FPC
> của panel TL040HDS20 (datasheet panel hoặc schematic mainboard Hackberry-Pi_Zero) rồi thêm
> connector + gán net trong `gen_pcb.py` — xem [display.md](display.md).

## Hình học carrier (nguồn: template uHAT MIT + mechanical drawing Pi Zero)

- **Lỗ mount M2.5** (drill Ø2.7mm): 2 lỗ trên carrier thẳng hàng 2 lỗ của Pi — **cách nhau
  58mm**, hàng lỗ cách mép board Pi 3.5mm. Carrier bắt vào Pi bằng 2 lỗ này + spacer/ốc →
  pogo áp lên pads với lực ổn định.
- **Grid pad**: pitch 2.54 × 2.54mm, dài 48.26mm (20 cột × 2 hàng), căn giữa theo chiều dài
  board.
- Vị trí grid so với **tâm lỗ mount trái** (trục Y dương hướng vào giữa board): header nằm
  trên đường thẳng qua 2 lỗ mount (cách mép 3.5mm), 2 hàng pad ở ±1.27mm quanh đường đó.
  Pad lẻ (pin 1, 3, …) ở hàng trong: pin 1 tại **(+4.87mm, +1.27mm)**; pad chẵn (pin 2 = 5V, …)
  ở hàng sát mép: pin 2 tại **(+4.87mm, −1.27mm)**; mỗi cột tiếp theo **+2.54mm theo X**.
  (Bản trước ghi hàng thứ hai ở +3.81mm — sai phía.) Đối chiếu lại với mechanical drawing
  Pi Zero trước khi đặt hàng PCB.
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

Nguồn: IP5306 5V → JPWR → 2 pogo 5V (pad 2/4) + 3 pogo GND (pad 6/9/14).
Stemma I2C: header `JI2C` = 3V3 / GND / GPIO10 (SDA) / GPIO11 (SCL). Hub upstream nối
data-only vào cổng OTG micro-USB của Pi — xem [power.md](power.md).
