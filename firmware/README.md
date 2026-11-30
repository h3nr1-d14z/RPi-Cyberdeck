# Firmware bàn phím (RP2040)

**Bộ file remap v2 sẵn dùng nằm ở [`remap-v2/`](remap-v2/) — chép đè lên source gốc rồi
compile, không phải sửa tay. Có sẵn `remap-v2/prebuilt/bb9900_via.uf2` để nạp thẳng.**
Quy trình build, bảng chân đầy đủ, các lỗi gốc đã sửa và lớp tương thích QMK master:
[remap-v2/README.md](remap-v2/README.md).

Tái dùng QMK source của [ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard)
(MIT — giữ nguyên copyright notice trong các file fork).

## Chuẩn bị

```sh
qmk setup                      # theo docs.qmk.fm
cp -r <repo>/QMK\ source\ code/bb9900  <qmk-dir>/keyboards/bb9900
```

**QMK master yêu cầu `keyboard.json`**: chép `firmware/remap-v2/keyboard.json` vào
`keyboards/bb9900/keyboard.json` và xoá `info.json` gốc, nếu không CLI báo
`Invalid keyboard: bb9900` (thiếu file) hoặc lint lỗi (thừa info.json).

## Khi đổi chân theo PCB

Chân GPIO RP2040 nằm ở 3 nơi, luôn phải khớp routing PCB (và bảng `U1_NETS`/`ROWS`/`COLS`
trong `tools/gen_pcb.py`):

| File | Nội dung cần khớp |
|---|---|
| `keyboard.json` | `matrix_pins.rows` (8), `matrix_pins.cols` (7), `backlight.pin` |
| `config.h` | `I2C1_SDA_PIN`/`I2C1_SCL_PIN` (phải là cặp I2C1 hợp lệ), `BACKLIGHT_PWM_DRIVER`/`CHANNEL` (phải đúng slice/kênh PWM của `backlight.pin`) |
| `keymaps/*/trackpad.c` | `pin_TP_RESET` |
| `keymaps/*/keymap.c` | `pin_BLK_TP`; `DOME_ROW`/`DOME_COL` nếu đổi ô dome |

Tóm tắt remap v2 (chỉ dùng 20 chân edge GP0–15, GP26–29 của module RP2040-Zero):
rows GP1–8, cols GP9–15, TP I2C SDA/SCL GP26/27, TP RESET GP28, TP backlight GP29,
kbd backlight GP0. TP MOTION bỏ trống, TP SHUTDOWN nối GND.

Nguồn chân: schematic chính thức RP2040-Zero (Waveshare) + wiki: module bung đúng 20 GPIO
ra viền (GP0–15, GP26–29); GPIO16–25 không ra edge (16 dính WS2812, còn lại solder pads).

## Build và nạp

```sh
qmk compile -kb bb9900 -km via       # hoặc -km default
```

File `.uf2` xuất ra → giữ BOOT, cắm USB, kéo thả file vào đĩa `RPI-RP2`
(hoặc nhấn RESET 2 lần trong 0.5s — double-tap reset đã bật).

## Kiểm tra sau nạp

1. Trackpad nằm sau RP2040 nên `i2cdetect` trên Pi không thấy nó. Dùng `evtest`/`libinput
   list-devices` trên Pi: phải thấy 1 thiết bị HID keyboard + 1 HID mouse.
2. Đọc reg `0x00` trackpad = `0x83` (xác nhận I2C đúng) — thêm log QMK tạm nếu cần.
3. Gõ thử từng phím → `evtest` hiển thị keycode đúng. Nhấn dome trackpad → `BTN_LEFT`.
4. Kiểm tra hướng con trỏ (code giữ hoán đổi trục X/Y của bản gốc — xem docs/trackpad.md).
5. Vào https://use.vial.rocks hoặc VIA app → remap layer 1/2 theo ý.

## Viability check trước khi gửi PCB

Chạy `qmk compile` ngay khi sửa xong keyboard.json/config.h/trackpad.c (chưa cần PCB) để
bắt lỗi cú pháp chân/chỉ số matrix sớm — một lần build mất khoảng 1 phút.
