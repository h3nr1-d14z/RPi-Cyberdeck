# Màn hình 4" 720×720 (ST7701, DPI)

Mua panel trơn (không có board HDMI/DSI đính kèm) — chính là loại HackberryPi dùng: DPI
parallel + SPI để nạp chuỗi init, backlight 1 chân.

## Raspberry Pi OS (04/2022 trở đi) — đường chuẩn

Thêm vào `/boot/config.txt`:

```
dtoverlay=vc4-kms-dpi-hyperpixel4sq
```

Overlay này có sẵn trong kernel Raspberry Pi (không cần build dtbo). Lần boot đầu màn đen —
đợi LED nhấp nháy xong, tắt nguồn, bật lại.

Đường SPI init panel + backlight đã nằm trong overlay:
SPI bit-bang trên GPIO26/27/18 (CS), backlight `gpio-backlight` GPIO19, I2C bit-bang
GPIO10/11 (bản gốc gắn touch ft5406; bản này để trống cho Stemma I2C).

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
