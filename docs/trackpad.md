# Trackpad quang Avago ADBS-A320 (BlackBerry 9900)

Nguồn: [stolen/blackberry_trackpad](https://github.com/stolen/blackberry_trackpad) (MIT) +
driver mẫu `trackpad.c` trong repo BB9900-USB-keyboard.

## Đặc tính

| Thông số | Giá trị |
|---|---|
| I2C address | `0x3B` (chip lỗi/dây nhầm rail → `0x33`, không dùng được) |
| Product ID (reg `0x00`) | `0x83` — đọc khi bring-up để xác nhận |
| Registers chính | `0x02` MOTION (bit7 = có chuyển động), `0x03` DELTA_X, `0x04` DELTA_Y |
| Logic | 3.3V, pull-up I2C 3kΩ |
| DVDD (pin 5) | **+1.8V riêng** — LDO XC6206P182; internal LDO của chip bị disable |
| VDD (pin 6) | +2.6..3.3V |

## Pinout flex (FPC 0.3mm dual-row, pads hướng ra, flex bên trái)

| Pin | Chức năng | Nối tới |
|---|---|---|
| 1, 2 | Dome switch A/B (nút nhấn trackpad) | vào matrix như một phím |
| 3 | Backlight LED − | trở 200Ω → open-drain MCU (GP0) |
| 4 | Backlight LED + | 3.3V |
| 5 | DVDD | rail 1.8V |
| 6 | VDDA, VDDIO, VLED+ | 3.3V |
| 7, 12 | GND | GND |
| 8 | NRST | pull-up 3.3V + GP16 (MCU kéo low 100ms lúc init) |
| 9 | I2C SDA | pull-up 3k → 3.3V, tới MCU |
| 10 | MOTION_N | interrupt active-low, input-high GP22 |
| 11 | I2C SCL | pull-up 3k → 3.3V, tới MCU |
| 13 | SHTDWN | GP24 (kéo low = hoạt động) |

## Connector

Flex mỏng 0.1mm + dual-row có notch. Hirose FH35C-17S được xác nhận khớp (2 chân mỗi bên
bỏ trống); connector fake màu trắng có thể lệch kích thước inside. Dán thêm kapton để tăng
độ dày nếu flex lỏng.

## Driver

Tái dùng `trackpad.c` của BB9900-USB-keyboard (chạy trên RP2040, không phải Pi):

- Poll `REG_MOTION`; nếu bit7 set → đọc delta, nhân gain ×2.0, đẩy vào báo cáo USB HID mouse.
- **Lưu ý**: code gốc đọc `REG_DELTA_X` vào biến `y` và `REG_DELTA_Y` vào biến `x` — hoán đổi
  có chủ ý theo hướng lắp trackpad của ZitaoTech. Khi lắp theo PCB của mình, kiểm tra hướng
  di chuyển và bỏ/giữ chỗ hoán đổi này cho khớp.
- Init: SHUTDOWN low → NRST low 100ms → high → I2C sẵn sàng. Muốn bật thêm finger-presence
  detection và burst mode: đọc phần Power-up notes, trang 15 trong datasheet ADBS-A320
  (có sẵn trong cả 2 repo trên).

Datasheet: `Docs/Avago-ADBS-A320-datasheet.pdf` trong repo BB9900-USB-keyboard.
