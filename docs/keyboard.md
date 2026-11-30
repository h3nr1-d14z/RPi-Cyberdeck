# Bàn phím BlackBerry 9900

## Matrix

Nguồn: `info.json` từ [ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard)
(MIT) — matrix **8 rows × 7 cols = 42 vị trí phím**, diode hướng **COL2ROW** (1N4148WS SOD-323 mỗi phím; pad 1 footprint = cathode = phía ROW).

| | Chân RP2040 (remap v2 — chỉ dùng 20 chân edge GP0–15, GP26–29) |
|---|---|
| Rows (8) | GP1, GP2, GP3, GP4, GP5, GP6, GP7, GP8 |
| Cols (7) | GP9, GP10, GP11, GP12, GP13, GP14, GP15 |

Mapping gốc của ZitaoTech (GP7,6,5,4,3,2,1,20 / GP8,9,11,12,13,14,19) dùng được chip trơn
nhưng không dùng được module RP2040-Zero — bảng remap đầy đủ trong
[firmware/remap-v2/README.md](../firmware/remap-v2/README.md).

Bố trí phím theo `layouts.LAYOUT` trong `keyboard.json` (firmware/remap-v2): 2 phím hàng trên, 5 phím, 3 hàng QWERTY
10 phím, 5 phím hàng dưới (2 phím góc phải dưới = lệnh chuyển layer 1/2). Backlight bàn phím
GP0 (PWM, 1 mức + breathing) → Q1 2N7002 → LED flex.

Khi vẽ PCB phím: route đúng cặp (row, col) mỗi vị trí theo `matrix` trong `keyboard.json` — đổi
thứ tự chân tại MCU được, miễn keyboard.json khớp PCB (xem firmware/README.md).

## PCB phím

- 2 lớp, kích thước theo flex 9900 (~60×35mm) + cổng FPC cho trackpad + chỗ gắn RP2040-Zero.
- **Connector flex phím**: pitch/pin count phải đo trên flex thật khi có hàng — đơn hàng khác
  nhau có thể khác đầu nối. Đo trước, đặt connector sau.
- RP2040-Zero hàn thẳng (castellated pads, dễ hàn tay). Module chỉ bung 20 GPIO ra viền:
  GP0–15, GP26–29; **GP16 nối WS2812 on-board — tránh**, GP17–25 chỉ có điểm hàn đáy
  (schematic Waveshare). Matrix 15 + trackpad 4 (I2C SDA/SCL GP26/27, RESET GP28,
  backlight GP29) + KBD_BL 1 (GP0) = đúng 20 chân edge, đã remap xong trong netlist và
  firmware. MOTION của trackpad bỏ trống, SHTDWN nối GND để đủ chỗ cho I2C. Footprint vẽ từ STEP file của module (link trong
  hardware/README.md).
- Nút dome switch của trackpad (pin 1/2 flex trackpad) đưa vào matrix ô (7,5) qua D43;
  firmware gán click chuột trái.
- 2 nút hông: đã có SW1/SW2 trên PCB (matrix 6,0 / 7,6).
- Backlight phím: GP0 → R4 1k → gate Q1 **AO3400A** (logic-level; 2N7002 có Vgs(th) tới 2.5V,
  chỉ vừa đủ ở 3.3V) (R6 100k kéo gate xuống GND để LED tắt khi MCU
  chưa khởi động); LED flex nối 3.3V → R7 → J4. Giá trị R7 (100Ω mặc định) chỉnh khi đo
  LED thật — 0Ω nếu flex có sẵn trở.

## Firmware

QMK + VIA/VIAL, source gốc MIT: `QMK source code/bb9900/` trong repo BB9900-USB-keyboard.
Quy trình build và danh sách remap chân: [firmware/README.md](../firmware/README.md).

Keymap mặc định gốc: layer 0 = QWERTY đầy đủ; Ctrl giữ → mouse dpi ×2; Alt giữ → dpi ÷2;
CapsLock → bật backlight + trackpad thành scroll wheel. Giữ nguyên hành vi này trong fork.
