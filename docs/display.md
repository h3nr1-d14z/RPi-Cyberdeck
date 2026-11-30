# Màn hình 4" 720×720 (ST7701, DPI)

Mua panel trơn (không có board HDMI/DSI đính kèm) — chính là loại HackberryPi dùng: DPI
parallel + SPI để nạp chuỗi init, backlight 1 chân.

## Raspberry Pi OS (04/2022 trở đi) — đường chuẩn

Thêm vào `/boot/firmware/config.txt` (Bookworm trở đi; OS cũ hơn: `/boot/config.txt`):

```
dtoverlay=vc4-kms-dpi-hyperpixel4sq
```

Overlay này có sẵn trong kernel Raspberry Pi (không cần build dtbo). Lần boot đầu màn đen —
đợi LED nhấp nháy xong, tắt nguồn, bật lại.

Đường SPI init panel + backlight đã nằm trong overlay:
SPI bit-bang MOSI GPIO26 / SCK GPIO27 / CS GPIO18, backlight `gpio-backlight` GPIO19, I2C
bit-bang GPIO10/11 (bản gốc gắn touch; bản này để trống cho Stemma I2C). DPI 18-bit chiếm
GPIO0–9, 12–17, 20–25 — tức overlay dùng **toàn bộ GPIO0–27** (bảng đầy đủ:
[pinout.md](pinout.md)).

## Panel TL040HDS20-B1502A — thông số (datasheet)

Nguồn: [spec Shanghai Top Display rev 2.0](https://core-electronics.com.au/attachments/localcontent/Specification_TL040HDS20-B1502A_20221208_120974c2ec2.pdf)
+ [schematic Hackberry-Pi Q10](https://github.com/ZitaoTech/Hackberry-Pi_Zero/blob/main/Schematic/Schematic_HackberryPi_Q10.pdf) (MIT).

| Mục | Giá trị |
|---|---|
| FPC | 40 chân, pitch 0.5mm; connector theo datasheet: **Omron XF2M-4015-1A** (LCSC C225713 ghi "Double-Sided Contacts, Top and Bottom Entry" → không sợ chọn sai mặt; mô tả footprint KiCad ghi "top-side contacts" — chỉ ảnh hưởng mô tả, pad giống nhau) |
| VCI (= IOVCC) | 2.8–3.3V (typ 3.0), ≤65mA. Mức logic VIH ≥ 0.7·VCI → GPIO 3.3V dùng thẳng |
| Backlight | 8 LED = 2 nhánh × 4 nối tiếp; **40mA tổng** (typ, max 50mA), VF 12.8V typ / 14V max |
| Driver | 3-line SPI + RGB 18-bit; DB0–5 = B0–5, DB6–11 = G0–5, DB12–17 = R0–5 |
| Timing typ | PCLK ~35MHz; H: 720 + FP 44 / sync 2 / BP 46; V: 720 + FP 16 / sync 2 / BP 18 |

## Mạch panel trên carrier (đã có trong `gen_pcb.py`)

| Chân panel | Tín hiệu | Nối tới |
|---|---|---|
| 1 | LEDA | `VLED` — đầu ra boost U2 |
| 2, 3 | LEDK1, LEDK2 | `LED_FB` → R2 30.9Ω → GND (dòng không đổi) |
| 4, 34, 40, MP | GND | GND |
| 5 | VCI | `+3V3_LCD` — LDO U1 ME6211C33 từ 5V |
| 6 | RESET | RC 10k (R1) lên VCI + 100nF (C4) xuống GND — giống Hackberry, không tốn GPIO |
| 7, 8 | IM1/IM0 | NC (theo datasheet) |
| 9, 10 | SDA, SCK | GPIO26 / GPIO27 qua **solder jumper JP1/JP2 — mặc định HỞ** (xem dưới) |
| 11 | CS | GPIO18 |
| 12–15 | PCLK, DE, VSYNC, HSYNC | GPIO0, 1, 2, 3 |
| 16–21 | DB0–5 (B0–5) | GPIO20–25 |
| 22–27 | DB6–11 (G0–5) | GPIO12–17 |
| 28–33 | DB12–17 (R0–5) | GPIO4–9 |
| 35–39 | touch | NC (panel không touch) |

- **Map màu** lấy theo mainboard Hackberry-Pi (cùng panel, cùng overlay, đã chạy thật):
  GPIO4–9 = đỏ, 12–17 = lục, 20–25 = lam. Map đọc từ ảnh schematic (không có file nguồn
  KiCad) — nếu màu đỏ/lam bị đảo khi chạy thử thì là lỗi map, sửa được bằng phần mềm
  (overlay tuỳ chỉnh với thứ tự RGB khác) nên **không phải làm lại PCB**.
- **SPI init**: Hackberry để SDA/SCK của panel không nối (panel tự khởi tạo), chỉ nối CS.
  Carrier làm giống vậy nhưng có JP1/JP2: nếu panel lên màn trắng/đen, nhỏ thiếc nối 2 jumper
  để overlay `hyperpixel4sq` gửi chuỗi init ST7701 qua GPIO26/27.
- **Backlight**: boost MT3540-F23 (U2, cùng chip Hackberry dùng) chạy chế độ **dòng không
  đổi**: LEDA = Vout, 2 cathode gộp vào FB, R2 = 1.23V / 40mA = 30.9Ω. Khác Hackberry (đặt
  áp cố định 14V + MOSFET 10Ω — dòng phụ thuộc VF từng panel). D2 zener 18V từ Vout về FB
  kẹp Vout ~19V nếu hở LED/rút FPC (switch chịu 28–30V); khi đó dòng 40mA chạy qua zener
  → ~0.72W, nên D2 phải là **zener 18V ≥1W gói SMA** (vd 1SMA4746/SMAZ18 — chốt mã LCSC khi đặt),
  không dùng BZT52 SOD-123 (0.5W). Lấy nguồn từ 5V (~130mA). EN =
  GPIO19 (`gpio-backlight` của overlay) + R3 100k kéo xuống → tắt khi Pi chưa boot; PWM vào
  EN để dim được nếu fork overlay sang `pwm-backlight`. TPS61040DBVR (LCSC C7722) cùng sơ đồ
  chân, thay thế được (VFB 1.233V → giữ 30.9Ω).
- Cuộn cảm L1 4.7µH, Isat ≥ 1.5A, cỡ 4×4mm: footprint `L_Cenker_CKCS4030` — **chọn part có
  kích thước pad khớp footprint** (hoặc đổi footprint theo part đã mua) trước khi đặt PCB.

## Kali / RetroPie / OS cũ hơn — đường legacy

```
dtoverlay=hyperpixel4
overscan_left=0
overscan_right=0
overscan_top=0
overscan_bottom=0
framebuffer_width=720
enable_dpi_lcd=1
display_default_lcd=1
dpi_group=2
dpi_mode=87
dpi_output_format=0x5f026
dpi_timings=720 0 20 20 40 720 0 15 15 15 0 0 0 60 0 36720000 4
```

+ copy `hyperpixel4.dtbo` (file trong repo Hackberry-Pi_Zero/Screen) vào `/boot/overlays/`.

## Lưu ý vận hành

- **Màn nhấp nháy/sọc** khi mới flash SD hoặc wake từ screen blank: driver có nguồn nhưng
  chưa có tín hiệu. Tắt screen blanking (Raspberry Pi OS: `consoleblank=0` trong cmdline,
  tắt screensaver desktop). Thường tự hồi phục sau ~1h chạy.
- **Mini-HDMI vẫn dùng được** như display thứ hai (`vcgencmd display_power 0/1`).
- Backlight chỉ on/off qua overlay chuẩn; muốn dim mượt: fork overlay đổi `gpio-backlight`
  → `pwm-backlight` trên GPIO19, và nút vật lý điều khiển qua `/sys/class/backlight`.
- **Kernel update** có thể phá overlay DPI (đã biết hiện tượng với HyperPixel series): pin
  kernel hoặc giữ file dtbo đã build cho đường legacy.
