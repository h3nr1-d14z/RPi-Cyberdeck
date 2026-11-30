# Bàn phím BlackBerry 9900

## Matrix

Nguồn: `info.json` từ [ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard)
(MIT) — matrix **8 rows × 7 cols = 42 vị trí phím**, diode hướng **COL2ROW** (1N4148 mỗi phím).

| | Chân RP2040 (remap v2 — chỉ dùng 20 chân edge GP0–15, GP26–29) |
|---|---|
| Rows (8) | GP1, GP2, GP3, GP4, GP5, GP6, GP7, GP8 |
| Cols (7) | GP9, GP10, GP11, GP12, GP13, GP14, GP15 |

Mapping gốc của ZitaoTech (GP7,6,5,4,3,2,1,20 / GP8,9,11,12,13,14,19) dùng được chip trơn
nhưng không dùng được module RP2040-Zero — bảng remap đầy đủ trong firmware/README.md.

Bố trí phím theo `layouts.LAYOUT` trong info.json: 2 phím hàng trên, 5 phím, 3 hàng QWERTY
10 phím, 5 phím hàng dưới (2 phím góc phải dưới = lệnh chuyển layer 1/2). Backlight bàn phím
GP25 (1 mức + breathing).

Khi vẽ PCB phím: route đúng cặp (row, col) mỗi vị trí theo `matrix` trong info.json — đổi
thứ tự chân tại MCU được, miễn info.json khớp PCB (xem firmware/README.md).

## PCB phím

- 2 lớp, kích thước theo flex 9900 (~60×35mm) + cổng FPC cho trackpad + chỗ gắn RP2040-Zero.
- **Connector flex phím**: pitch/pin count phải đo trên flex thật khi có hàng — đơn hàng khác
  nhau có thể khác đầu nối. Đo trước, đặt connector sau.
- RP2040-Zero hàn thẳng (castellated pads, dễ hàn tay). Module chỉ bung 20 GPIO ra viền:
  GP0–15, GP26–29; **GP16 nối WS2812 on-board — tránh**, GP17–25 chỉ có điểm hàn đáy
  (schematic Waveshare). Matrix 15 + trackpad 4 + KBD_BL 1 = đúng 20 chân edge, đã remap xong
  trong netlist và firmware/README.md. Footprint vẽ từ STEP file của module (link trong
  hardware/README.md).
- Nút dome switch của trackpad (pin 1/2 flex trackpad) đưa vào matrix như một phím thường.
- 2 nút hông (option của bản gốc) — bỏ qua v1.

## Firmware

QMK + VIA/VIAL, source gốc MIT: `QMK source code/bb9900/` trong repo BB9900-USB-keyboard.
Quy trình build và danh sách remap chân: [firmware/README.md](../firmware/README.md).

Keymap mặc định gốc: layer 0 = QWERTY đầy đủ; Ctrl giữ → mouse dpi ×2; Alt giữ → dpi ÷2;
CapsLock → bật backlight + trackpad thành scroll wheel. Giữ nguyên hành vi này trong fork.
