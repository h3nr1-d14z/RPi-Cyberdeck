# Hardware — netlist KiCad

Hai netlist s-expression chuẩn KiCad (format "E", KiCad 7/8), sinh bằng script và đã
validate: parse lại file, mọi node là chân có thật của libpart, không chân nào thuộc 2 net,
mọi label nằm đúng đầu chân của node tương ứng (tính từ `lib_symbols` trong file, giống
KiCad), matrix 42 vị trí khớp LAYOUT gốc. UUID tất định (uuid5) — chạy lại script không
tạo diff nếu bảng không đổi.

**Trạng thái kiểm tra (KiCad 10 `kicad-cli`):** ERC mức error = 0 cả 2 board; netlist xuất
từ schematic khớp file `.net` từng node. Cảnh báo còn lại là dự kiến: thư viện `custom`
chưa tồn tại (footprint/symbol tự làm) và symbol nhúng khác bản trong thư viện chuẩn. Mọi
footprint chuẩn (14 loại) đã đối chiếu với thư viện KiCad 10: tồn tại và đủ pad cho mọi chân
dùng trong netlist.

## ✅ Checklist BẮT BUỘC trước khi trả tiền đặt PCB

Không tick đủ thì chưa gửi JLCPCB — mỗi mục dưới đây nếu sai là phải làm lại board.

1. [ ] Mua linh kiện trước, **chờ hàng về rồi mới vẽ/đặt PCB** (flex/trackpad tháo máy hay
   khác lô).
2. [ ] Dò flex 9900 → gán net J1 trong `gen_pcb.py` (quy trình bên dưới).
3. [ ] Vẽ footprint `custom:*` (U1 RP2040-Zero từ STEP Waveshare, J1, J2, POGO1) — đo bằng
   thước kẹp trên linh kiện thật.
4. [ ] J2: xác định 4 pad bỏ trống của FH35C-17S khi cắm flex trackpad thật (docs/trackpad.md).
5. [ ] Pogo: đo đường kính thân + lỗ pad header Pi Zero thật; chốt lỗ footprint (~Ø1.15) và
   loại đầu (A2/Q, không B1) — docs/pinout.md.
6. [ ] L1 carrier: chốt part cuộn cảm khớp pad footprint `L_Cenker_CKCS4030` (hoặc đổi
   footprint).
7. [ ] In layout **tỉ lệ 1:1 ra giấy**, đặt Pi Zero + RP2040-Zero + connector thật lên để
   khớp lỗ mount, pogo, connector, hướng FPC panel.
8. [ ] Chạy lại: `gen_pcb.py --check`, ERC 2 board, đối chiếu netlist (AGENTS.md) và DRC
   trong KiCad PCB.
9. [ ] Đặt số lượng tối thiểu (5 board) cho lần đầu.

| Board | File | Nội dung |
|---|---|---|
| Bàn phím | `keyboard/keyboard.kicad_sch` | Schematic KiCad (A3): 101 symbols (+ GND/PWR_FLAG), 232 global label (kết nối bằng label) |
| Bàn phím | `keyboard/keyboard.net` | Netlist: 101 components, 70 nets |
| Carrier pogo | `carrier/carrier.kicad_sch` | Schematic KiCad (A3): 20 symbols (+ GND/PWR_FLAG), 111 global label |
| Carrier pogo | `carrier/carrier.net` | Netlist: 20 components, 38 nets — pogo + connector panel J3 + LDO VCI + boost backlight |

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
| `J2` | `custom:FPC_13P_0.3mm_dualrow` | Hirose FH35C-17S là tham chiếu đã được xác nhận khớp (2 chân mỗi bên bỏ trống). **Ánh xạ 13 chân → 17 pad chưa xác minh** — đo flex thật trước khi vẽ footprint (docs/trackpad.md) |
| `POGO1` | `custom:Pogo_PiZero_34` | Pin num = **số pad vật lý** của Pi (bảng mapping đầy đủ trong `docs/pinout.md`). Footprint: 34 pad Ø1.6/lỗ ~Ø1.15 (đo thân pogo thật), grid pitch 2.54, định vị theo 2 lỗ M2.5 cách nhau 58mm (pin1 tại +4.87/+1.27mm, pin2 tại +4.87/−1.27mm từ tâm lỗ trái). Khuyến nghị 4 lớp |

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

## Mapping SW ↔ matrix ↔ vị trí phím (thứ tự LAYOUT trong keyboard.json)

| SW | (row,col) | SW | (row,col) | SW | (row,col) |
|---|---|---|---|---|---|
| SW1 | (6,0) | SW15 | (4,4) | SW29 | (3,3) |
| SW2 | (7,6) | SW16 | (1,4) | SW30 | (5,3) |
| SW3 | (2,0) | SW17 | (6,3) | SW31 | (3,2) |
| SW4 | (4,0) | SW18 | (1,0) | SW32 | (5,2) |
| SW5 | (0,0) | SW19 | (0,3) | SW33 | (5,5) |
| SW6 | (5,0) | SW20 | (4,3) | SW34 | (3,5) |
| SW7 | (3,0) | SW21 | (2,2) | SW35 | (3,4) |
| SW8 | (1,1) | SW22 | (0,2) | SW36 | (5,4) |
| SW9 | (0,1) | SW23 | (0,5) | SW37 | (6,5) |
| SW10 | (1,3) | SW24 | (2,5) | SW38 | (2,3) |
| SW11 | (1,2) | SW25 | (2,4) | SW39 | (2,1) |
| SW12 | (4,2) | SW26 | (0,4) | SW40 | (3,1) |
| SW13 | (4,5) | SW27 | (6,4) | SW41 | (4,1) |
| SW14 | (1,5) | SW28 | (5,1) | SW42 | (6,2) |

- **SW1, SW2** = 2 nút hông (side buttons) — switch thật đặt trên PCB.
- **SW3–SW42** = switch nằm sẵn trong flex phím (tổng 42 SW + 43 diode D1–D43).
- **Dome switch** trackpad = ô matrix **(7,5)** — nối qua J2.1 (COL5) và J2.2 → D43 → ROW7.
  Firmware remap v2 gán ô này = click chuột trái (bắt theo vị trí trong `keymap.c`).

## Điện

- Carrier cấp 5V từ IP5306 lên Pi qua 2 pogo 5V (pad 2/4) + 3 pogo GND (pad 6/9/14); hub nối
  data-only vào cổng OTG micro-USB — xem `docs/power.md`.
- USB của RP2040 đến hub bằng **cáp USB-A → USB-C bán sẵn**, không qua PCB. Đặt module sao
  cho cổng USB-C + nút BOOT chạm được để nạp firmware.
- Chức năng từng GPIO trên carrier: `docs/display.md` + `docs/pinout.md`. Overlay màn dùng
  toàn bộ GPIO0–27 (DPI gồm cả GPIO22–25) nên carrier đưa đủ 28 GPIO lên pogo; không còn
  GPIO rảnh cho nút bấm.
- Trackpad: I2C1 GP26/GP27 (pull-up 3k R1/R2), RESET GP28 (pull-up 10k R5), MOTION bỏ
  trống, SHTDWN nối GND. Backlight phím: Q1 có R6 100k kéo gate xuống; R7 hạn dòng LED.
- Nguồn bàn phím: module RP2040-Zero lấy 5V từ USB-C của nó (VSYS để trống); chân 3V3 của
  module (LDO on-board) nuôi trackpad (trực tiếp + qua LDO 1.8V), pull-up và LED backlight — tổng vài
  chục mA, trong khả năng LDO module.
