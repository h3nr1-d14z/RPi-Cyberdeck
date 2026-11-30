# Hardware — netlist KiCad

Hai netlist s-expression chuẩn KiCad (format "E", KiCad 7/8), sinh bằng script và đã
validate: parse lại file, mọi node khớp chân libpart, không trùng ref, matrix 42 vị trí
khớp `info.json` gốc.

| Board | File | Nội dung |
|---|---|---|
| Bàn phím | `keyboard/keyboard.kicad_sch` | Schematic KiCad (A3): 98 symbols, 227 global label (kết nối bằng label) |
| Bàn phím | `keyboard/keyboard.net` | Netlist: 98 components, 71 nets |
| Carrier pogo | `carrier/carrier.kicad_sch` | Schematic KiCad (A3): 5 symbols, 43 global label |
| Carrier pogo | `carrier/carrier.net` | Netlist: 5 components, 31 nets |

Cả 4 file sinh tự động từ **`tools/gen_pcb.py`** — bảng thiết kế nằm trong script; sửa bảng rồi
chạy `python3 tools/gen_pcb.py` để regenerate + validate, không sửa tay file sinh ra.

## Mở file ra xem

- **`.kicad_sch`**: mở trực tiếp trong KiCad (File → Open → chọn file, hoặc kéo thả vào cửa
  sổ Eeschema). Schematic kết nối bằng **global label** (không vẽ dây dài) — chuẩn hay dùng
  cho schematic keyboard; mỗi chân có label trùng tên net tự nối với nhau.
- **`.net`**: plain text (s-expression), mở bằng editor nào cũng được; dùng để Update PCB
  from Netlist trong Pcbnew.
- Cả hai được sinh từ cùng một nguồn và đã đối chiếu chéo tự động: mọi label trong schematic
  khớp tên net của netlist, mọi symbol có đủ pin theo libpart, footprint khớp từng
  component. Format schematic: KiCad 8 (`version 20231120`), mở được bằng KiCad 8/9.

## Import vào KiCad

1. Tạo project KiCad mới cho từng board.
2. PCB Editor → `File → Import → Netlist...` → chọn `.net` → **Update PCB from Netlist**.
3. Footprint đã điền sẵn trong netlist (thư viện chuẩn KiCad); phần `custom:*` chọn/vẽ như
   bảng dưới.

## Footprint cần tự làm

| Ref | Placeholder | Việc cần |
|---|---|---|
| `U1` | `custom:RP2040-Zero` | **Pinout đã xác nhận** qua [schematic Waveshare](https://files.waveshare.com/upload/4/4c/RP2040_Zero.pdf): viền module chỉ có GP0–15, GP26–29 + 3V3/GND/VSYS; GP16 = WS2812 on-board; GP17–25 = điểm hàn đáy. Footprint vẽ từ [STEP file module](https://files.waveshare.com/upload/f/f7/RP2040_Zero_stp.zip). Firmware đã remap hết sang 20 chân edge (firmware/README.md) |
| `J1` | `custom:FPC_30P_0.3mm` | Flex 9900 **chưa có pinout công khai** (đã soát: bbkb-community.github.io, SolderParty, các repo ZitaoTech) → phải dò continuity, quy trình bên dưới |
| `J2` | `custom:FPC_13P_0.3mm_dualrow` | Hirose FH35C-17S là tham chiếu đã được xác nhận khớp (2 chân mỗi bên bỏ trống) |
| `POGO1` | `custom:Pogo_PiZero_32` | Pin num = **số pad vật lý** của Pi (bảng mapping đầy đủ trong `docs/pinout.md`). Footprint: 32 pad Ø1.5/lỗ Ø1.0, grid pitch 2.54, định vị theo 2 lỗ M2.5 cách nhau 58mm (pin1 tại +4.87/+1.27mm từ tâm lỗ trái). Khuyến nghị 4 lớp |

## Dò flex phím 9900 (bắt buộc trước khi route J1)

Flex 9900 là mắt xích chưa được công bố trong chuỗi mở Q10→Q20 (Q10: JoeN/arturo182 đã publish;
Q20: schematic HackberryPi_Q20 + [solderparty/bbq20kbd_hw](https://github.com/solderparty/bbq20kbd_hw)
đầy đủ KiCad). Quy trình dò:

1. Cắm flex vào J1, đồng hồ đo continuity giữa các pads.
2. Nhấn một phím (ví dụ Q) → cặp pads thông nhau khi nhấn = cặp (ROW, COL) của phím đó.
   Lập bảng đủ 42 phím.
3. Gán net `ROWn`/`COLn` vào pads theo bảng mapping SW↔matrix bên dưới — keymap.c không phải đổi.

Dự phòng nếu 9900 khan hàng: chuyển sang **Q20** — pinout + schematic công khai đầy đủ,
chiều ngang 54.97mm (9900: 56.91mm), chỉnh vỏ nhẹ.

## Mapping SW ↔ matrix ↔ vị trí phím (thứ tự LAYOUT trong info.json)

| SW | (row,col) | SW | (row,col) | SW | (row,col) |
|---|---|---|---|---|---|
| SW1 | (6,0) | SW15 | (1,4) | SW29 | (5,3) |
| SW2 | (7,6) | SW16 | (6,3) | SW30 | (3,2) |
| SW3 | (2,0) | SW17 | (1,0) | SW31 | (5,2) |
| SW4 | (4,0) | SW18 | (0,3) | SW32 | (5,5) |
| SW5 | (0,0) | SW19 | (4,3) | SW33 | (3,5) |
| SW6 | (5,0) | SW20 | (2,2) | SW34 | (3,4) |
| SW7 | (3,0) | SW21 | (0,2) | SW35 | (5,4) |
| SW8 | (1,1) | SW22 | (0,5) | SW36 | (6,5) |
| SW9 | (0,1) | SW23 | (2,5) | SW37 | (2,3) |
| SW10 | (1,3) | SW24 | (2,4) | SW38 | (2,1) |
| SW11 | (1,2) | SW25 | (0,4) | SW39 | (3,1) |
| SW12 | (4,2) | SW26 | (6,4) | SW40 | (4,1) |
| SW13 | (4,5) | SW27 | (5,1) | SW41 | (6,2) |
| SW14 | (1,5) | SW28 | (3,3) | — | — |

- **SW1, SW2** = 2 nút hông (side buttons) — switch thật đặt trên PCB.
- **SW3–SW41** = switch nằm sẵn trong flex phím.
- **Dome switch** trackpad = ô matrix **(7,5)** — nối qua J2.1 (COL5) và J2.2 → D43 → ROW7.
  Firmware cần thêm keycode cho ô này vào keymap.

## Điện

- Carrier cấp 5V từ IP5306 lên Pi qua 2 pogo 5V (pad 2/4) + 3 pogo GND (pad 6/9/14); hub nối
  data-only vào cổng OTG micro-USB — xem `docs/power.md`.
- USB của RP2040 đến hub bằng **cáp USB-A → USB-C bán sẵn**, không qua PCB. Đặt module sao
  cho cổng USB-C + nút BOOT chạm được để nạp firmware.
- Chức năng từng GPIO trên carrier: `docs/display.md` + `docs/pinout.md`. GPIO24/25 chủ động
  không đưa lên pogo.
