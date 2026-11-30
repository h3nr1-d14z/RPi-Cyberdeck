# RPi-Cyberdeck — handheld Linux terminal tự chế (HackberryPi Zero bản tối ưu chi phí)

Cyberdeck bỏ túi tự chế: Pi Zero 2 W + panel 720×720 + bàn phím BlackBerry 9900 + trackpad quang.
Mục tiêu: ~$65–125 tự lắp (panel AliExpress; +~$22 nếu mua panel PiHut) thay vì $135–165 mua bản lắp sẵn, và mỗi
khối đều có thể thay thế. Chi tiết giá: [docs/BOM.md](docs/BOM.md).

## Lựa chọn đã chốt (2026-11-30)

| Khối | Chọn | Cơ sở |
|---|---|---|
| SBC | Raspberry Pi Zero 2 W (không header) | hệ sinh thái tốt nhất, tái dùng overlay màn của HackberryPi |
| Bàn phím | Flex BlackBerry 9900 + PCB matrix 8×7 riêng | matrix và firmware QMK công khai, MIT |
| MCU phím | Module RP2040-Zero (chip trơn: ngoài phạm vi v1) | tái dùng QMK source của ZitaoTech, gồm cả driver trackpad (remap chân + sửa lỗi) |
| Con trỏ | Trackpad quang Avago ADBS-A320 qua I2C → USB HID mouse | protocol công khai, code mẫu MIT |
| Màn | Panel trơn 4" 720×720 ST7701, nối DPI | overlay `vc4-kms-dpi-hyperpixel4sq` có sẵn trong kernel RPi OS |
| Nguồn | IP5306 + pin Nokia BL-5C | rẻ, sẵn ở VN |
| Kết nối Pi | **Pogo pin** trên carrier PCB (không hàn header) | Pi Zero 2 W mặc định không có header; pogo giữ Pi nguyên vẹn |

## Kiến trúc

```mermaid
flowchart LR
  USB-C --> IP5306
  BL5C[BL-5C] --> IP5306
  IP5306 -- "5V, ≤2A" --> PI[Pi Zero 2 W<br/>qua pogo pin GPIO 5V/GND]
  PI -- "OTG micro-USB<br/>(data, ID→GND)" --> HUB[Hub SL2.1A<br/>2 cổng]
  HUB --> USBA[1 cổng USB-A rảnh]
  MCU[RP2040<br/>QMK + VIA] -- "USB HID<br/>keyboard+mouse" --> HUB
  KB["Matrix phím 9900<br/>8 rows × 7 cols"] --> MCU
  TP[Trackpad A320<br/>I2C 0x3B] -- "I2C1 GP26/27" --> MCU
  PI -- "DPI GPIO0–9, 12–17, 20–25" --> LCD[Panel ST7701<br/>720×720]
  PI -- "CS GPIO18 (SPI 26/27 qua jumper)" --> LCD
  PI -- "GPIO19 → EN" --> BL[Boost MT3540<br/>LED 40mA]
  BL --> LCD
  PI -- "I2C bit-bang<br/>GPIO10/11" --> STEMMA[Stemma I2C<br/>mở rộng]
```

Điểm khác bản gốc HackberryPi Zero: hub 2 cổng (RP2040 + 1 USB-A), không có khay pin đôi đổi nóng, MCU là
module RP2040-Zero hàn thủ công được thay vì chip bóc, và toàn bộ kết nối Pi ↔ board là pogo pin.

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/BOM.md](docs/BOM.md) | Linh kiện, giá tham khảo, nguồn mua |
| [docs/pinout.md](docs/pinout.md) | Phân bổ GPIO Pi, thiết kế carrier pogo pin, chân RP2040 |
| [docs/keyboard.md](docs/keyboard.md) | Matrix 9900, PCB phím, firmware QMK/VIA |
| [docs/trackpad.md](docs/trackpad.md) | Avago ADBS-A320: điện áp, connector, driver |
| [docs/display.md](docs/display.md) | Panel ST7701 720×720: DPI, SPI init, backlight |
| [docs/power.md](docs/power.md) | IP5306 + BL-5C, hub USB, đường OTG |
| [firmware/README.md](firmware/README.md) | Build firmware phím từ QMK source gốc |
| [firmware/remap-v2/README.md](firmware/remap-v2/README.md) | File QMK remap sẵn, bảng chân RP2040, lỗi gốc đã sửa, `.uf2` build sẵn |
| [hardware/README.md](hardware/README.md) | Netlist/schematic KiCad, footprint cần tự làm, quy trình dò flex 9900 |

> 🤖 **AI agents** (Claude/Codex/Cursor/Copilot...): đọc [`AGENTS.md`](AGENTS.md) trước khi sửa bất kỳ
> thứ gì — đặc biệt quy tắc không sửa tay các file `hardware/` (chúng được sinh từ `tools/gen_pcb.py`).

## Phases

1. **Đặt hàng linh kiện** theo [BOM](docs/BOM.md) — flex 9900 và trackpad tháo máy là mặt hàng
   không ổn định nguồn hàng, đặt trước, ship 2–3 tuần.
2. **PCB phím + carrier pogo** — bàn phím 2 lớp, carrier khuyến nghị 4 lớp, gửi JLCPCB.
   Carrier đã có connector panel + LDO + boost backlight. Còn thiếu trước khi gửi (cần
   linh kiện thật): footprint `custom:*`, pinout flex 9900 (J1), ánh xạ FH35C-17S cho J2 —
   xem **checklist trước khi đặt PCB** trong [hardware/README.md](hardware/README.md).
3. **Firmware** — ✅ đã xong phần không cần phần cứng: remap v2 + sửa lỗi gốc, compile được
   trên QMK master, có `.uf2` build sẵn. Còn lại: kiểm tra hướng trục trackpad khi lắp.
4. **OS + driver** — Raspberry Pi OS Lite, overlay màn, kiểm tra HID combo qua hub.
5. **Case 3D** — tham chiếu STL của HackberryPi_Zero, chỉnh theo kích thước PCB mình.
6. **Tinh chỉnh** — dim backlight (PWM GPIO19), đo pin, tighten vỏ.

## Rủi ro chính

- **DPI qua pogo pin**: pixel clock ~37 MHz qua 22 điểm tiếp xúc lò xo. Ép chặt carrier,
  travel ngắn; nếu màn nhiễu → chuyển hammer-header (ép, không cần mỏ hàn) hoặc hàn header.
- **Kernel update** có thể phá overlay DPI — pin phiên bản kernel hoặc giữ lại dtbo đã build.
- **IP5306 tự ngắt ở tải nhẹ** — xem [docs/power.md](docs/power.md).
- **Nguồn flex 9900 / trackpad tháo máy** không ổn định — phương án dự phòng: Q20 (schematic
  công khai đầy đủ trong repo HackberryPi_Zero).

## Credits

Thiết kế này tái sử dụng mã nguồn và tài liệu mở, MIT license:

- [ZitaoTech/Hackberry-Pi_Zero](https://github.com/ZitaoTech/Hackberry-Pi_Zero) — kiến trúc gốc, overlay màn, STL case
- [ZitaoTech/BB9900-USB-keyboard](https://github.com/ZitaoTech/BB9900-USB-keyboard) — QMK source 9900 + trackpad + backlight
- [stolen/blackberry_trackpad](https://github.com/stolen/blackberry_trackpad) — pinout và điện áp trackpad 9900
- [raspberrypi/linux](https://github.com/raspberrypi/linux) — overlay `vc4-kms-dpi-hyperpixel4sq`

Khi fork firmware phải giữ nguyên dòng copyright/MIT notice của tác giả gốc.
