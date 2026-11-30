# Trackpad quang Avago ADBS-A320 (BlackBerry 9900)

Nguồn: [stolen/blackberry_trackpad](https://github.com/stolen/blackberry_trackpad) (MIT) +
driver mẫu `trackpad.c` trong repo BB9900-USB-keyboard.

## Đặc tính

| Thông số | Giá trị |
|---|---|
| I2C address | `0x3B` (chip lỗi/dây nhầm rail → `0x33`, không dùng được) |
| Product ID (reg `0x00`) | `0x83` — đọc khi bring-up để xác nhận |
| Registers chính | `0x02` MOTION (bit7 = có chuyển động), `0x03` DELTA_X, `0x04` DELTA_Y |
| Logic | 3.3V, pull-up I2C 3kΩ; I2C tối đa 400kHz, hỗ trợ repeated start |
| DVDD (pin 5) | **+1.8V riêng** — LDO XC6206P182; internal LDO của chip bị disable |
| VDD (pin 6) | +2.6..3.3V |

## Pinout flex (FPC 0.3mm dual-row, pads hướng ra, flex bên trái)

| Pin | Chức năng | Nối tới |
|---|---|---|
| 1, 2 | Dome switch A/B (nút nhấn trackpad) | vào matrix như một phím |
| 3 | Backlight LED − | trở 200Ω (R3) → GPIO MCU **GP29** (sink: GP29 low = sáng) |
| 4 | Backlight LED + | 3.3V |
| 5 | DVDD | rail 1.8V (U2 XC6206P182) |
| 6 | VDDA, VDDIO, VLED+ | 3.3V |
| 7, 12 | GND | GND |
| 8 | NRST | pull-up 10k (R5) → 3.3V + **GP28** (MCU kéo low 100ms lúc init) |
| 9 | I2C SDA | pull-up 3k (R1) → 3.3V, **GP26** (I2C1 SDA) |
| 10 | MOTION_N | **bỏ trống** — firmware poll `REG_MOTION` qua I2C, không cần ngắt |
| 11 | I2C SCL | pull-up 3k (R2) → 3.3V, **GP27** (I2C1 SCL) |
| 13 | SHTDWN | **nối GND** (SHTDWN thấp = chip hoạt động; firmware gốc chỉ giữ low) |

Ghi chú backlight: LED+ cố định 3.3V, LED− qua R3 về GP29 → GP29 **low** thì LED sáng.
Firmware remap v2 đã đảo mức so với bản gốc cho khớp mạch này: CapsLock bật → GP29 low → đèn
sáng báo chế độ scroll.

## Connector

Flex mỏng 0.1mm + dual-row có notch (chân chẵn một mặt, chân lẻ mặt kia). Hirose
FH35C-17S-0.3SHW(50) (17 vị trí, pitch 0.3mm, tiếp xúc trên + dưới, LCSC C2889268) được xác nhận khớp (2 chân mỗi bên
bỏ trống); connector fake màu trắng có thể lệch kích thước inside. Dán thêm kapton để tăng
độ dày nếu flex lỏng.

> ⚠️ Schematic hiện mô hình J2 là 13 chân logic (`Conn_01x13`). Connector thật FH35C-17S có
> 17 vị trí — **ánh xạ 13 chân flex → 17 pad chưa được xác minh**. Khi vẽ footprint
> `custom:FPC_13P_0.3mm_dualrow`, đo flex thật và datasheet FH35C để gán 4 pad dư (bỏ trống)
> cho đúng, rồi cập nhật `gen_pcb.py` nếu đổi sang 17 chân.

## Driver

Tái dùng `trackpad.c` của BB9900-USB-keyboard (chạy trên RP2040, không phải Pi):

- Poll `REG_MOTION`; nếu bit7 set → đọc delta (int8), nhân gain ×2, clamp ±127, đẩy vào báo
  cáo USB HID mouse. Bản remap v2 đã sửa lỗi tràn số của code gốc — chi tiết trong
  `firmware/remap-v2/README.md`.
- **Lưu ý**: code đọc `REG_DELTA_X` vào biến `y` và `REG_DELTA_Y` vào biến `x` — hoán đổi
  có chủ ý theo hướng lắp trackpad của ZitaoTech. Khi lắp theo PCB của mình, kiểm tra hướng
  di chuyển và bỏ/giữ chỗ hoán đổi này cho khớp.
- Init: NRST low 100ms → high → I2C sẵn sàng (SHTDWN đã nối GND cứng trên PCB).
  Datasheet: chip **không tự reset khi cấp nguồn — NRST phải được kéo xuống rồi lên mỗi lần
  cấp điện** (firmware làm việc này trong `pointing_device_init`; R5 10k chỉ giữ mức cao lúc
  MCU chưa chạy). Xung tối thiểu 20µs.
- Datasheet còn gợi ý chuỗi khởi tạo thanh ghi (0x60=0xE4, 0x62/0x63 tốc độ, 0x1C burst...)
  — firmware gốc không ghi các thanh ghi này mà vẫn chạy trên sản phẩm thật của ZitaoTech,
  nên giữ nguyên; chỉ thêm nếu trackpad chạy kém.
- Xác minh từ [datasheet ADBS-A320](https://github.com/stolen/blackberry_trackpad/blob/HEAD/docs/Avago-ADBS-A320-datasheet.pdf):
  NRST active-low; SHTDWN active-high ("set to low when not used"); MOTION là output CMOS
  active-low ("open when not used"); địa chỉ 0x3B ứng với A0=0, A1=NC (cố định trong module). Muốn bật thêm finger-presence
  detection và burst mode: đọc phần Power-up notes, trang 15 trong datasheet ADBS-A320
  (có sẵn trong cả 2 repo trên).

Datasheet: `Docs/Avago-ADBS-A320-datasheet.pdf` trong repo BB9900-USB-keyboard.
