# Firmware bàn phím (RP2040)

**Bộ file remap v2 sẵn dùng nằm ở [`remap-v2/`](remap-v2/) — chép đè lên source gốc rồi
compile, không phải sửa tay.** Phần dưới là quy trình chi tiết.

Tái dùng QMK source của [ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard)
(MIT — giữ nguyên copyright notice trong các file fork).

## Chuẩn bị

```sh
qmk setup                      # theo docs.qmk.fm
cp -r <repo>/QMK\ source\ code/bb9900  <qmk-dir>/keyboards/bb9900
```

**QMK master yêu cầu thêm `keyboard.json`**: chép `firmware/remap-v2/keyboard.json` vào
`keyboards/bb9900/keyboard.json`, nếu không CLI sẽ báo `Invalid keyboard: bb9900`.

## Remap chân theo PCB của mình

PCB của ta khác PCB của ZitaoTech nên chân GPIO RP2040 có thể phải đổi. Đổi ở 3 chỗ, luôn
nhất quán với routing PCB:

| File | Nội dung cần khớp |
|---|---|
| `keyboards/bb9900/info.json` | `matrix_pins.rows` (8), `matrix_pins.cols` (7), `backlight.pin` |
| `keyboards/bb9900/keymaps/default/trackpad.c` (hoặc `via/`) | `pin_TP_SHUTDOWN`, `pin_TP_MOTION`, `pin_TP_RESET`, `pin_BLK_KBD`, `pin_BLK_TP` |
| keymap.c | không đổi nếu matrix khớp; đổi nếu đảo thứ tự vị trí phím |

Gốc (ZitaoTech) → bản mình (chỉ dùng 20 chân edge GP0–15, GP26–29 của module RP2040-Zero):

| Tín hiệu | Gốc | Mình | Lý do đổi |
|---|---|---|---|
| ROW0–7 | GP7, 6, 5, 4, 3, 2, 1, 20 | GP1, 2, 3, 4, 5, 6, 7, 8 | GP19/20 không phải chân edge |
| COL0–6 | GP8, 9, 11, 12, 13, 14, 19 | GP9, 10, 11, 12, 13, 14, 15 | như trên |
| TP RESET | GP16 | GP27 | GP16 nối thẳng WS2812 on-board — dùng sẽ nháy LED |
| TP MOTION | GP22 | GP26 | GP22 chỉ có điểm hàn đáy module |
| TP SHUTDOWN | GP24 | GP28 | GP24 solder-only |
| TP backlight | GP0 | GP29 | dồn GP0 cho kbd backlight |
| Kbd backlight | GP25 | GP0 | GP25 solder-only |

Nguồn chân: schematic chính thức RP2040-Zero (Waveshare) + wiki: module bung đúng 20 GPIO
ra viền (GP0–15, GP26–29); GPIO16–25 không ra edge (16 dính WS2812, còn lại solder pads).

## Build và nạp

```sh
qmk compile -kb bb9900 -km default   # hoặc -km via (khuyên dùng: remap online)
```

File `.uf2` xuất ra → giữ BOOTSEL, cắm USB, kéo thả file vào đĩa `RPI-RP2`.

## Kiểm tra sau nạp

1. `sudo i2cdetect` không liên quan — trackpad nằm trên RP2040. Dùng `evtest`/`libinput
   list-devices` trên Pi: phải thấy 1 thiết bị HID keyboard + 1 HID mouse.
2. Đọc reg `0x00` trackpad = `0x83` (xác nhận I2C đúng) — thêm log QMK tạm nếu cần.
3. Gõ thử từng phím → `evtest` hiển thị keycode đúng.
4. Vào https://use.vial.rocks hoặc VIA app → remap layer 1/2 theo ý.

## Viability check trước khi gửi PCB

Chạy `qmk compile` ngay khi sửa xong info.json/trackpad.h (chưa cần PCB) để bắt lỗi cú pháp
chân/chỉ số matrix sớm — compile chỉ mất vài giây.
