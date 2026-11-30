# Firmware remap v2 — file thay thế sẵn cho QMK

Bộ 3 file này là bản **đã remap chân** của QMK source gốc
[ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard) (MIT)
để chạy trên module **RP2040-Zero** của PCB bàn phím trong repo này
(chỉ dùng 20 chân edge GP0–15, GP26–29; lý do chi tiết trong `../README.md`).

| File | Thay gì trong source gốc |
|---|---|
| `info.json` | `keyboards/bb9900/info.json` — rows GP1–8, cols GP9–15, backlight GP0. **LAYOUT 42 vị trí giữ nguyên** |
| `trackpad.c` | `keyboards/bb9900/keymaps/default/trackpad.c` (và bản trong `via/`) — SHUTDOWN GP28, MOTION GP26, RESET GP27, BLK_KBD GP0, BLK_TP GP29 |
| `keymap.c` | `keymaps/default/keymap.c` — pin_BLK_KBD GP0, pin_BLK_TP GP29. Keymap 3 layer giữ nguyên |

Còn lại dùng nguyên bản gốc: `config.h`, `mcuconf.h`, `rules.mk`, `keymaps/*/rules.mk`,
`trackpad.h` (không chứa chân nào), `via.json`.

## Build

```sh
qmk setup                                    # lần đầu
cp -r <BB9900-USB-keyboard>/QMK\ source\ code/bb9900 <qmk-firmware>/keyboards/bb9900
cp firmware/remap-v2/info.json   <qmk-firmware>/keyboards/bb9900/info.json
cp firmware/remap-v2/keyboard.json <qmk-firmware>/keyboards/bb9900/keyboard.json   # QMK master BẮT BUỘC file này
cp firmware/remap-v2/trackpad.c  <qmk-firmware>/keyboards/bb9900/keymaps/default/trackpad.c
cp firmware/remap-v2/keymap.c    <qmk-firmware>/keyboards/bb9900/keymaps/default/keymap.c
# nếu dùng keymap via: chép trackpad.c + keymap.c vào keymaps/via/ nữa (nội dung giống hệt)
qmk compile -kb bb9900 -km via               # hoặc -km default
```

File `.uf2` xuất ra → giữ BOOT trên RP2040-Zero, cắm USB, kéo thả vào đĩa `RPI-RP2`.

**Đã compile thành công** với QMK master (2026-11) + ARM toolchain 15.3.rel2:
`prebuilt/bb9900_via.uf2` (81KB) — nạp thẳng không cần build lại nếu dùng đúng remap v2.

## Lớp tương thích QMK master (2024 → 2026)

Ba thay đổi đã vá trong `trackpad.c`/`keymap.c` (không đổi logic):

| Vấn đề | Fix |
|---|---|
| QMK master yêu cầu `keyboard.json` per-keyboard | thêm `keyboard.json` = nội dung info.json |
| GPIO helpers đổi tên (`setPinOutput`→`gpio_set_pin_output`, `writePinHigh`→`gpio_write_pin_high`, `setPinInputHigh`→`gpio_set_pin_input_high`) | `#define` alias ở đầu file |
| I2C helpers đổi tên (`i2c_writeReg`→`i2c_write_register`, `i2c_readReg`→`i2c_read_register`) | `#define` alias |
| `KC_BTN1/2/3` đổi thành `MS_BTN1/2/3` | `#define` alias |
| Source gốc reference `isScrollMode/isBoostMode/isSlowMode` nhưng **không định nghĩa** → link fail | định nghĩa 3 flag + logic Ctrl×2 / Alt÷2 / CapsLock=scroll theo README gốc |

## Chênh so với gốc

| Tín hiệu | Gốc | v2 |
|---|---|---|
| ROW0–7 | GP7, 6, 5, 4, 3, 2, 1, 20 | GP1, 2, 3, 4, 5, 6, 7, 8 |
| COL0–6 | GP8, 9, 11, 12, 13, 14, 19 | GP9, 10, 11, 12, 13, 14, 15 |
| TP RESET | GP16 (đè WS2812) | GP27 |
| TP MOTION | GP22 | GP26 |
| TP SHUTDOWN | GP24 | GP28 |
| TP backlight | GP0 | GP29 |
| Kbd backlight | GP25 | GP0 |

Dome switch (ô matrix 7,5) chưa có keycode trong keymap gốc — khi route xong PCB, thêm
một vị trí vào `LAYOUT` (info.json) + một key vào `keymap.c`, ví dụ gán `KC_BTN3`.
