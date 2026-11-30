# Firmware remap v2 — file thay thế sẵn cho QMK

Bộ 4 file này là bản **đã remap chân** của QMK source gốc
[ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard) (MIT)
để chạy trên module **RP2040-Zero** của PCB bàn phím trong repo này
(chỉ dùng 20 chân edge GP0–15, GP26–29; lý do chi tiết trong `../README.md`).

| File | Thay file nào trong source gốc | Nội dung đổi |
|---|---|---|
| `keyboard.json` | `keyboards/bb9900/info.json` (**xoá** file này) → `keyboards/bb9900/keyboard.json` | rows GP1–8, cols GP9–15, backlight GP0. **LAYOUT 42 vị trí giữ nguyên** |
| `config.h` | `keyboards/bb9900/config.h` | I2C1 SDA GP26 / SCL GP27; backlight PWM `PWMD0` kênh A (đúng slice của GP0); bỏ LED double-tap GP25 |
| `trackpad.c` | `keymaps/default/trackpad.c` **và** `keymaps/via/trackpad.c` | RESET GP28; bỏ SHUTDOWN/MOTION (xem dưới); sửa toán delta |
| `keymap.c` | `keymaps/default/keymap.c` **và** `keymaps/via/keymap.c` | BLK_TP GP29 (đảo mức: low = sáng); backlight phím giao cho QMK driver; dome switch = click trái |

Còn lại dùng nguyên bản gốc: `mcuconf.h` (đã bật PWM0), `halconf.h`, `rules.mk`,
`keymaps/*/rules.mk`, `keymaps/*/config.h`, `trackpad.h` (không chứa chân nào), `via.json`.

## Build

```sh
qmk setup                                    # lần đầu
Q=<qmk-firmware>/keyboards/bb9900
R=firmware/remap-v2
cp -r <BB9900-USB-keyboard>/QMK\ source\ code/bb9900 $Q
rm $Q/info.json                              # QMK master: chỉ giữ keyboard.json (tránh lỗi lint)
cp $R/keyboard.json $R/config.h $Q/
for k in default via; do cp $R/trackpad.c $R/keymap.c $Q/keymaps/$k/; done
qmk compile -kb bb9900 -km via               # hoặc -km default
```

File `.uf2` xuất ra → giữ BOOT trên RP2040-Zero, cắm USB, kéo thả vào đĩa `RPI-RP2`.

**Đã compile thành công** (2026-11-30) với QMK master `261e936c14` + ARM toolchain
15.3.rel2: `prebuilt/bb9900_via.uf2` (77KB) — nạp thẳng không cần build lại nếu PCB đúng
remap v2. `qmk lint` chỉ còn báo "keymap via should not exist" (chính sách repo QMK:
keymap VIA để ở userspace) — không ảnh hưởng build cục bộ.

## Phân bổ chân (20 chân edge, dùng hết)

| Tín hiệu | Gốc | v2 | Ghi chú |
|---|---|---|---|
| ROW0–7 | GP7, 6, 5, 4, 3, 2, 1, 20 | GP1–GP8 | GP19/20 không ra viền |
| COL0–6 | GP8, 9, 11, 12, 13, 14, 19 | GP9–GP15 | |
| TP I2C SDA / SCL | GP18 / GP23 | **GP26 / GP27** | I2C1; GP18/23 chỉ là pad hàn đáy |
| TP RESET | GP16 (đè WS2812) | GP28 | pull-up 10k R5 trên PCB |
| TP MOTION | GP22 | — (bỏ trống) | gốc set input nhưng **không bao giờ đọc**; firmware poll `REG_MOTION` qua I2C |
| TP SHUTDOWN | GP24 | — (nối GND) | gốc chỉ giữ low suốt; SHTDWN thấp = chip chạy |
| TP backlight | GP0 | GP29 | sink qua R3: low = sáng. CapsLock bật → sáng + chế độ scroll |
| Kbd backlight | GP25 | GP0 | PWM slice 0 kênh A |

## Sửa lỗi so với source gốc

| Vấn đề | Fix |
|---|---|
| `backlight.pin` đổi chân nhưng `config.h` vẫn `PWMD4`/kênh B (của GP25) → backlight phím không chạy | `config.h`: `PWMD0` + `RP2040_PWM_CHANNEL_A` |
| `board_init` ghi high GP0 đè lên PWM backlight | bỏ; chỉ khởi tạo chân TP backlight trong `keyboard_pre_init_user` |
| Delta: `int8_t x = (x<127?x:x-256)*2.0` → +127 lật dấu, \|d\|≥64 tràn, Boost ×2 tràn tiếp | tính `int16_t`, clamp ±127, bỏ float |
| Scroll (CapsLock) cuộn 2 nấc mỗi lần poll — quá nhanh; không có cuộn ngang | bộ chia `SCROLL_DIV` = 16 + cuộn ngang |
| `read_register8` bỏ qua lỗi I2C, trả biến chưa khởi tạo | kiểm tra status, lỗi → 0 (không chuyển động) |
| Dome switch (ô 7,5) không có keycode | bắt theo vị trí trong `process_record_user` → `MS_BTN1`. Không thêm vào `LAYOUT` để giữ khớp `via.json` |

## Lớp tương thích QMK master (2024 → 2026)

| Vấn đề | Fix |
|---|---|
| QMK master yêu cầu `keyboard.json` per-keyboard | `keyboard.json` thay `info.json`; bỏ `console`/`command` (trùng mặc định) |
| GPIO helpers đổi tên (`setPinOutput`→`gpio_set_pin_output`, …) | dùng tên mới trực tiếp |
| `KC_BTN1/2/3` đổi thành `MS_BTN1/2/3` | dùng tên mới trực tiếp |
| Source gốc reference `isScrollMode/isBoostMode/isSlowMode` nhưng **không định nghĩa** → link fail | định nghĩa 3 flag + logic Ctrl×2 / Alt÷2 / CapsLock=scroll theo README gốc |
