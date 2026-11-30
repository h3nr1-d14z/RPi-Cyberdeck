#!/usr/bin/env python3
"""gen_pcb.py — single source of truth cho 4 file PCB của RPi-Cyberdeck.

Sinh: hardware/{keyboard,carrier}/{*.net,*.kicad_sch} từ BẢNG THIẾT KẾ dưới đây,
rồi tự validate chéo (label ↔ net, pin ↔ libpart, footprint ↔ component).

Chạy:  python3 tools/gen_pcb.py           # sinh + validate
       python3 tools/gen_pcb.py --check   # chỉ validate file hiện có

Sửa thiết kế ở BẢNG (ROWS/COLS/POS/U1_NETS/CARRIER_BCM/...) rồi chạy lại —
không sửa tay file .net/.kicad_sch.
"""
import os, re, sys, uuid as _uuid

HERE = os.path.dirname(os.path.abspath(__file__))
DATE, REV = "2026-11-30", "2"   # ngay/rev thiet ke - tang khi doi bang
ROOT = os.path.join(os.path.dirname(HERE), "hardware")

# ============================ BẢNG THIẾT KẾ ============================
# RP2040-Zero: chỉ 20 GPIO ra viền (GP0-15, GP26-29). GP16 = WS2812 on-board — KHÔNG dùng.
ROWS = ["GP1", "GP2", "GP3", "GP4", "GP5", "GP6", "GP7", "GP8"]          # ROW0..ROW7
COLS = ["GP9", "GP10", "GP11", "GP12", "GP13", "GP14", "GP15"]           # COL0..COL6
# Trackpad: I2C1 = GP26 (SDA) / GP27 (SCL) — cặp I2C1 hợp lệ duy nhất còn trên viền.
# MOTION (J2.10) bỏ trống: firmware poll REG_MOTION qua I2C, không đọc chân này.
# SHTDWN (J2.13) nối cứng GND: chip chạy khi SHTDWN thấp, firmware gốc chỉ giữ low.
U1_NETS = {"GP0": "KBD_BL", "GP26": "TP_SDA", "GP27": "TP_SCL",
           "GP28": "TP_RST", "GP29": "TP_BL",
           "3V3": "+3V3", "GND": "GND"}
# 42 vị trí phím (row, col) — thứ tự = LAYOUT trong info.json của BB9900-USB-keyboard (MIT)
POS = [(6,0),(7,6),(2,0),(4,0),(0,0),(5,0),(3,0),
       (1,1),(0,1),(1,3),(1,2),(4,2),(4,5),(1,5),(4,4),(1,4),(6,3),
       (1,0),(0,3),(4,3),(2,2),(0,2),(0,5),(2,5),(2,4),(0,4),(6,4),
       (5,1),(3,3),(5,3),(3,2),(5,2),(5,5),(3,5),(3,4),(5,4),(6,5),
       (2,3),(2,1),(3,1),(4,1),(6,2)]
DOME_CELL = (7, 5)   # dome switch trackpad = ô matrix trống duy nhất; qua J2.1 (COL5), J2.2→D43→ROW7

# Carrier: BCM GPIO -> pad vật lý trên header 40-pin chuẩn Pi
BCM2PAD = {0:27,1:28,2:3,3:5,4:7,5:29,6:31,7:26,8:24,9:21,10:19,11:23,12:32,13:33,
           14:8,15:10,16:36,17:11,18:12,19:35,20:38,21:40,22:15,23:16,24:18,25:22,26:37,27:13}
# Overlay vc4-kms-dpi-hyperpixel4sq dùng HẾT GPIO0–27 (nguồn: rpi-6.6.y broadcom/bcm270x.dtsi
# + overlays/vc4-kms-dpi-hyperpixel.dtsi):
#   DPI dpi_18bit_cpadhi_gpio0 = GPIO 0-9, 12-17, 20-25 (22 chân, ALT2)
#   SPI init 27 (SCK) / 26 (MOSI) / 18 (CS) · backlight 19 · i2c-gpio 10 (SDA) / 11 (SCL)
DPI_BCM = list(range(10)) + list(range(12, 18)) + list(range(20, 26))
CARRIER_BCM = list(range(28))                       # 28 tín hiệu, không còn GPIO rảnh
# Panel TL040HDS20-B1502A: FPC 40 chan pitch 0.5mm (datasheet Shanghai Top Display rev 2.0,
# muc pin assignment). DB0-5 = B0-5, DB6-11 = G0-5, DB12-17 = R0-5; DBn o chan 16+n.
# Map mau theo mainboard Hackberry-Pi (cung panel + cung overlay): GPIO4-9 = R, 12-17 = G, 20-25 = B.
LCD_FIXED = {12: 0, 13: 1, 14: 2, 15: 3, 11: 18}          # PCLK, DE, VSYNC, HSYNC, CS  (chan -> GPIO)
LCD_DATA = {16 + n: b for n, b in enumerate(list(range(20, 26)) + list(range(12, 18)) + list(range(4, 10)))}
LCD_NC = [7, 8, 35, 36, 37, 38, 39]                        # IM1/IM0 (NC), touch 35-39 (panel khong touch)
CARRIER_POWER = [("2","+5V"),("4","+5V"),("1","+3V3"),("6","GND"),("9","GND"),("14","GND")]

# ============================ EMIT NETLIST ============================
class Part:
    def __init__(s, lib, part, desc, pins):
        s.lib, s.part, s.desc, s.pins = lib, part, desc, pins
P = {}
def part(lib, name, desc, pins): P[(lib, name)] = Part(lib, name, desc, pins)

part("Device","R","Resistor",[("1","","passive"),("2","","passive")])
part("Device","C","Capacitor",[("1","","passive"),("2","","passive")])
# KiCad chuan: Device:D pin 1 = K, pin 2 = A; pad 1 cua MOI footprint diode = cathode (vach).
# Ban truoc gan 1=A -> 43 diode se bi han nguoc tren PCB.
part("Device","D","Diode",[("1","K","passive"),("2","A","passive")])
part("Device","D_Zener","Zener diode",[("1","K","passive"),("2","A","passive")])
part("Device","D_Schottky","Schottky diode",[("1","K","passive"),("2","A","passive")])
part("Device","L","Inductor",[("1","1","passive"),("2","2","passive")])
part("Jumper","SolderJumper_2_Open","Solder jumper, mac dinh HO",[("1","A","passive"),("2","B","passive")])
part("Regulator_Linear","ME6211C33M5","LDO 3.3V 500mA SOT-23-5",
     [("1","VIN","power_in"),("2","VSS","power_in"),("3","CE","passive"),("4","NC","no_connect"),("5","VOUT","power_out")])
part("custom","MT3540","Boost DC-DC 1.2MHz 28V (Aerosemi), SOT-23-5",
     [("1","SW","passive"),("2","GND","power_in"),("3","FB","passive"),("4","EN","passive"),("5","VIN","power_in")])
part("Connector_Generic_MountingPin","Conn_01x40_MountingPin","Connector 40 pin + mounting pad",
     [(str(i),"","passive") for i in range(1,41)] + [("MP","","passive")])
part("Transistor_FET","AO3400A","N-MOSFET logic-level (Vgs(th) ~1.45V)",[("1","G","passive"),("2","S","passive"),("3","D","passive")])
part("Regulator_Linear","XC6206P182","LDO 1.8V 200mA",
     [("1","VSS","power_in"),("2","VOUT","power_out"),("3","VIN","power_in")])
part("Switch","SW_Push","Push switch",[("1","1","passive"),("2","2","passive")])
EDGE = [f"GP{i}" for i in range(16)] + [f"GP{i}" for i in range(26, 30)]
part("custom","RP2040-Zero","Waveshare RP2040-Zero module (GPIO16=WS2812 on-board; GP17-25 solder-only)",
     [(n,"","passive") for n in EDGE] +
     [("3V3","","power_out"),("GND","","power_in"),("VSYS","","power_in")])
part("custom","Pogo_PiZero","34 pogo pin theo pad vat ly Pi Zero (pin num = so pad 1-40)",
     [(str(i),"","passive") for i in range(1, 41)])
for n in (30, 13, 2, 4):
    part("Connector_Generic", f"Conn_01x{n:02d}", f"Connector {n} pin",
         [(str(i), "", "passive") for i in range(1, n + 1)])

def build():
    comps, nets = [], {}
    def comp(ref, value, fp, key, note=None): comps.append(dict(ref=ref, value=value, fp=fp, key=key, note=note))
    def net(name, *nodes):
        if name in nets: nets[name].extend(nodes)
        else: nets[name] = list(nodes)
    def N(ref, pin, fn=None): return (ref, pin, fn)

    R0603 = "Resistor_SMD:R_0603_1608Metric"; C0603 = "Capacitor_SMD:C_0603_1608Metric"
    C0805 = "Capacitor_SMD:C_0805_2012Metric"; DSOD = "Diode_SMD:D_SOD-323F"
    SWFP = "Button_Switch_SMD:SW_SPST_TL3342"; SOT = "Package_TO_SOT_SMD:SOT-23"
    DSOD123 = "Diode_SMD:D_SOD-123"; DSMA = "Diode_SMD:D_SMA"; L4030 = "Inductor_SMD:L_Cenker_CKCS4030"
    JPFP = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"
    HDR = lambda n: "Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical" % n
    kb, cr = [], {}

    # ---------------- keyboard ----------------
    comp("U1","RP2040-Zero","custom:RP2040-Zero",("custom","RP2040-Zero"),
         "GPIO16 = WS2812 on-board KHONG dung; GP17-25 chi co diem han day")
    comp("U2","XC6206P182",SOT,("Regulator_Linear","XC6206P182"),
         "DVDD 1.8V cho trackpad. Torex XC6206P182MR SOT-23: 1 VSS, 2 VOUT, 3 VIN - hang clone co the khac chan, kiem tra datasheet part mua")
    comp("Q1","AO3400A",SOT,("Transistor_FET","AO3400A"),"switch backlight ban phim (LCSC C20917; 2N7002 chi vua du o Vgs 3.3V)")
    comp("R1","3k",R0603,("Device","R"),"pull-up TP_SDA")
    comp("R2","3k",R0603,("Device","R"),"pull-up TP_SCL")
    comp("R3","200R",R0603,("Device","R"),"backlight trackpad")
    comp("R4","1k",R0603,("Device","R"),"gate Q1")
    comp("R5","10k",R0603,("Device","R"),"pull-up TP_RST (giu trackpad khoi reset khi MCU chua init)")
    comp("R6","100k",R0603,("Device","R"),"pull-down gate Q1 (tat backlight khi GP0 high-Z luc boot)")
    comp("R7","100R",R0603,("Device","R"),"han dong LED backlight phim - chinh khi do flex; 0R neu flex co tro san")
    comp("C1","1uF",C0603,("Device","C"),"3V3 decoupling")
    comp("C2","1uF",C0603,("Device","C"),"1V8 decoupling")
    comp("C3","10uF",C0805,("Device","C"),"3V3 bulk")
    comp("J1","FPC_30P","custom:FPC_30P_0.3mm",("Connector_Generic","Conn_01x30"),
         "flex phim 9900 - do continuity roi gan net ROW/COL vao pads")
    comp("J2","FPC_13P_trackpad","custom:FPC_13P_0.3mm_dualrow",("Connector_Generic","Conn_01x13"),
         "flex trackpad A320; Hirose FH35C-17S tham chieu")
    comp("J4","KBD_BL",HDR(2),("Connector_Generic","Conn_01x02"),
         "backlight flex phim, A/K xac dinh khi co flex")
    for i in range(1, 43):
        comp(f"SW{i}","SW_Push",SWFP,("Switch","SW_Push"),"switch trong flex phim / side button")
    for i in range(1, 44):
        comp(f"D{i}","1N4148WS",DSOD,("Device","D"),"COL2ROW: anode=COL, cathode=ROW. 1N4148WS = SOD-323 (LCSC C2128); 1N4148W la SOD-123")

    for i, (r, c) in enumerate(POS, 1):
        net(f"KD{i}", N(f"SW{i}","2","2"), N(f"D{i}","2","A"))
    row_nodes = {f"ROW{r}": [N("U1", ROWS[r])] for r in range(8)}
    col_nodes = {f"COL{c}": [N("U1", COLS[c])] for c in range(7)}
    for i, (r, c) in enumerate(POS, 1):
        row_nodes[f"ROW{r}"].append(N(f"D{i}","1","K"))
        col_nodes[f"COL{c}"].append(N(f"SW{i}","1","1"))
    col_nodes[f"COL{DOME_CELL[1]}"].append(N("J2","1","1"))          # dome switch
    net("KD43", N("J2","2","2"), N("D43","2","A"))
    row_nodes[f"ROW{DOME_CELL[0]}"].append(N("D43","1","K"))
    for k, v in row_nodes.items(): net(k, *v)
    for k, v in col_nodes.items(): net(k, *v)
    U1 = {v: k for k, v in U1_NETS.items()}
    net("TP_SDA",        N("J2","9","9"),  N("R1","2","2"), N("U1", U1["TP_SDA"]))
    net("TP_SCL",        N("J2","11","11"), N("R2","2","2"), N("U1", U1["TP_SCL"]))
    net("TP_RST",        N("J2","8","8"),   N("R5","2","2"), N("U1", U1["TP_RST"]))
    net("BLKTP_K",       N("J2","3","3"),   N("R3","1","1"))
    net("TP_BL",         N("R3","2","2"),   N("U1", U1["TP_BL"]))
    net("+1V8",          N("J2","5","5"),   N("U2","2","VOUT"), N("C2","1","1"))
    net("KBD_BL",        N("U1", U1["KBD_BL"]), N("R4","1","1"))
    net("Q1G",           N("R4","2","2"),   N("Q1","1","G"), N("R6","1","1"))
    net("BLK_A",         N("R7","2","2"),   N("J4","1","1"))
    net("BLK_K",         N("Q1","3","D"),   N("J4","2","2"))
    net("+3V3", N("J2","6","6"), N("J2","4","4"), N("U2","3","VIN"), N("C1","1","1"),
        N("C3","1","1"), N("R1","1","1"), N("R2","1","1"), N("R5","1","1"), N("R7","1","1"),
        N("U1","3V3"))
    net("GND",  N("J2","7","7"), N("J2","12","12"), N("J2","13","13"), N("U2","1","VSS"),
        N("C1","2","2"), N("C2","2","2"), N("C3","2","2"), N("Q1","2","S"), N("R6","2","2"),
        N("U1","GND"))
    kb = (comps[:], dict(nets))

    # ---------------- carrier ----------------
    comps.clear(); nets.clear()
    comp("POGO1","Pogo_34P","custom:Pogo_PiZero_34",("custom","Pogo_PiZero"),
         "34 pogo dat theo pad vat ly Pi Zero; pin num = so pad vat ly (1-40)")
    comp("JPWR","5V_in",HDR(2),("Connector_Generic","Conn_01x02"),"tu module IP5306 VOUT")
    comp("JI2C","Stemma_I2C",HDR(4),("Connector_Generic","Conn_01x04"),"3V3/GND/SDA(GPIO10)/SCL(GPIO11)")
    comp("C1","10uF",C0805,("Device","C"),"5V bulk")
    FPC40 = "Connector_FFC-FPC:Omron_XF2M-4015-1A_1x40-1MP_P0.5mm_Horizontal"
    comp("J3","XF2M-4015-1A",FPC40,("Connector_Generic_MountingPin","Conn_01x40_MountingPin"),
         "panel TL040HDS20 - connector datasheet panel chi dinh; tiep xuc 2 mat (LCSC C225713)")
    SOT5 = "Package_TO_SOT_SMD:SOT-23-5"
    comp("U1","ME6211C33M5G",SOT5,("Regulator_Linear","ME6211C33M5"),"VCI panel 3.3V (LCSC C82942)")
    comp("C2","1uF",C0603,("Device","C"),"LDO in")
    comp("C3","1uF",C0603,("Device","C"),"LDO out / VCI")
    comp("R1","10k",R0603,("Device","R"),"RC reset panel (nhu Hackberry)")
    comp("C4","100nF",C0603,("Device","C"),"RC reset panel")
    comp("U2","MT3540-F23",SOT5,("custom","MT3540"),"boost backlight, VFB 1.23V (LCSC C181783); TPS61040DBVR C7722 cung chan")
    comp("L1","4.7uH",L4030,("Device","L"),"Isat >= 1.5A, 4x4mm - chon part khop pad footprint")
    comp("D1","B5819W",DSOD123,("Device","D_Schottky"),"Schottky 40V 1A")
    comp("D2","Zener_18V_1W",DSMA,("Device","D_Zener"),
         "OVP: ho LED/rut FPC -> Vout kep ~19V (< 28V SW max); luc do zener chiu ~18V x 40mA = 0.72W -> can >=1W, goi SMA (vd 1SMA4746 / SMAZ18)")
    comp("C5","10uF",C0805,("Device","C"),"boost in")
    comp("C6","4.7uF/25V",C0805,("Device","C"),"boost out >= 25V")
    comp("R2","30.9R",R0603,("Device","R"),"sense: I = 1.23V/30.9 = 40mA tong (2 nhanh x 20mA)")
    comp("R3","100k",R0603,("Device","R"),"pull-down EN: backlight tat khi Pi chua boot")
    comp("JP1","SPI_SDA",JPFP,("Jumper","SolderJumper_2_Open"),"HO mac dinh (nhu Hackberry): panel tu init; han de dung SPI init cua overlay")
    comp("JP2","SPI_SCK",JPFP,("Jumper","SolderJumper_2_Open"),"HO mac dinh; han cung JP1")
    phys = [(str(BCM2PAD[b]), f"GPIO{b}") for b in CARRIER_BCM] + CARRIER_POWER
    phys.sort(key=lambda t: int(t[0]))
    assert len(phys) == 34 and len({p for p, _ in phys}) == 34
    for pad, nm in phys: net(nm, N("POGO1", pad))
    # panel
    for pin, b in list(LCD_FIXED.items()) + list(LCD_DATA.items()): net(f"GPIO{b}", N("J3", str(pin)))
    assert len(LCD_FIXED) + len(LCD_DATA) == 23 and sorted(LCD_DATA) == list(range(16, 34))
    net("GPIO26", N("JP1","1","A")); net("LCD_SDA", N("JP1","2","B"), N("J3","9"))
    net("GPIO27", N("JP2","1","A")); net("LCD_SCK", N("JP2","2","B"), N("J3","10"))
    net("+3V3_LCD", N("U1","5","VOUT"), N("C3","1","1"), N("J3","5"), N("R1","1","1"))
    net("LCD_RST", N("R1","2","2"), N("C4","1","1"), N("J3","6"))
    # backlight: LEDA = Vout, LEDK1+LEDK2 -> FB -> R2 -> GND (dong khong doi)
    net("BL_SW",  N("U2","1","SW"), N("L1","2","2"), N("D1","2","A"))
    net("VLED",   N("D1","1","K"), N("C6","1","1"), N("D2","1","K"), N("J3","1"))
    net("LED_FB", N("J3","2"), N("J3","3"), N("U2","3","FB"), N("R2","1","1"), N("D2","2","A"))
    net("GPIO19", N("U2","4","EN"), N("R3","1","1"))
    net("+5V", N("JPWR","1","1"), N("C1","1","1"), N("U1","1","VIN"), N("U1","3","CE"), N("C2","1","1"),
        N("U2","5","VIN"), N("L1","1","1"), N("C5","1","1"))
    net("GND", N("JPWR","2","2"), N("C1","2","2"), N("JI2C","2","2"), N("U1","2","VSS"), N("C2","2","2"),
        N("C3","2","2"), N("C4","2","2"), N("U2","2","GND"), N("C5","2","2"), N("C6","2","2"),
        N("R2","2","2"), N("R3","2","2"), N("J3","4"), N("J3","34"), N("J3","40"), N("J3","MP"))
    net("+3V3", N("JI2C","1","1"))
    net("GPIO10", N("JI2C","3","3"))                 # SDA i2c-gpio
    net("GPIO11", N("JI2C","4","4"))                 # SCL i2c-gpio
    cr = (comps[:], dict(nets))
    return kb, cr

def esc(s): return s.replace('"','')
def emit_netlist(comps, nets, src):
    L=['(export (version "E")',
       '\t(design (source "%s") (date "%s") (tool "custom-pi gen_pcb.py"))'%(esc(src), DATE),
       '\t(components']
    for c in comps:
        lib, partn = c["key"]
        L.append('\t\t(comp (ref "%s") (value "%s") (footprint "%s")'%(c["ref"],esc(c["value"]),esc(c["fp"])))
        if c["note"]: L.append('\t\t\t(property (name "Note") (value "%s"))'%esc(c["note"]))
        L.append('\t\t\t(libsource (lib "%s") (part "%s") (description "%s"))'%(lib,partn,esc(P[(lib,partn)].desc)))
        L.append('\t\t\t(sheetpath (names "/") (tstamps "/"))')
        L.append('\t\t)')
    L.append('\t)')
    L.append('\t(libparts')
    seen = set()
    for c in comps:
        k = c["key"]
        if k in seen: continue
        seen.add(k); p = P[k]
        L.append('\t\t(libpart (lib "%s") (part "%s") (description "%s")'%(p.lib,p.part,esc(p.desc)))
        L.append('\t\t\t(pins')
        for num, name, typ in p.pins:
            nm = (' (name "%s")' % name) if name else ''
            L.append('\t\t\t\t(pin (num "%s")%s (type "%s"))'%(num, nm, typ))
        L.append('\t\t\t)')
        L.append('\t\t)')
    L.append('\t)')
    L.append('\t(nets')
    for code, (name, nodes) in enumerate(sorted(nets.items()), 1):
        L.append('\t\t(net (code "%d") (name "%s")'%(code, esc(name)))
        for ref, pin, fn in nodes:
            fn = (' (pinfunction "%s")' % fn) if fn else ''
            L.append('\t\t\t(node (ref "%s") (pin "%s")%s)'%(ref, pin, fn))
        L.append('\t\t)')
    L.append('\t)')
    L.append(')')
    return "\n".join(L) + "\n"

# ============================ EMIT SCHEMATIC ============================
def rect_pins(cols, y0, dx_left, dx_right):
    n = len(cols)//2
    return [(c, dx_left, y0-2.54*k, 0) for k, c in enumerate(cols[:n])] + \
           [(c, dx_right, y0-2.54*k, 180) for k, c in enumerate(cols[n:])]
GEO={}
GEO[("Device","R")]      = dict(ref="R", rect=(-2.54,-1.016,2.54,1.016), pins=[("1",-5.08,0,0),("2",5.08,0,180)])
GEO[("Device","C")]      = dict(ref="C", rect=(-2.54,-1.016,2.54,1.016), pins=[("1",-5.08,0,0),("2",5.08,0,180)])
GEO[("Device","D")]      = dict(ref="D", rect=(-2.54,-2.54,2.54,2.54), pins=[("1",5.08,0,180),("2",-5.08,0,0)],
    draw=[('poly',[-2.54,2.54,-2.54,-2.54,2.54,0,-2.54,2.54],'none'),('line',[2.54,-2.54,2.54,2.54],'none')])
GEO[("Device","D_Zener")]    = dict(GEO[("Device","D")])
GEO[("Device","D_Schottky")] = dict(GEO[("Device","D")])
GEO[("Device","L")]      = dict(ref="L", rect=(-2.54,-1.016,2.54,1.016), pins=[("1",-5.08,0,0),("2",5.08,0,180)])
GEO[("Jumper","SolderJumper_2_Open")] = dict(ref="JP", rect=(-2.54,-1.016,2.54,1.016), pins=[("1",-5.08,0,0),("2",5.08,0,180)])
_sot5 = dict(ref="U", rect=(-5.08,-5.08,5.08,5.08))
GEO[("Regulator_Linear","ME6211C33M5")] = dict(_sot5, pins=[("1",-7.62,2.54,0),("3",-7.62,0,0),("2",0,-7.62,90),
                                                         ("5",7.62,2.54,180),("4",7.62,-2.54,180)])
GEO[("custom","MT3540")] = dict(_sot5, pins=[("5",-7.62,2.54,0),("4",-7.62,0,0),("2",0,-7.62,90),
                                             ("1",7.62,2.54,180),("3",7.62,-2.54,180)])
GEO[("Connector_Generic_MountingPin","Conn_01x40_MountingPin")] = dict(ref="J", rect=(-12.7,-29.21,12.7,26.67),
    pins=rect_pins([str(i) for i in range(1,41)], 24.13, -15.24, 15.24) + [("MP",0,-31.75,90)])
GEO[("Switch","SW_Push")]= dict(ref="SW", rect=(-2.54,-1.27,2.54,1.27), pins=[("1",-5.08,0,0),("2",5.08,0,180)],
    draw=[('circ',[-2.54,0,0.635],'none'),('circ',[2.54,0,0.635],'none'),('line',[-2.54,0,2.54,0],'none')])
GEO[("Transistor_FET","AO3400A")] = dict(ref="Q", rect=(-5.08,-3.81,5.08,3.81),
    pins=[("1",-7.62,2.54,0),("2",-7.62,-2.54,0),("3",7.62,0,180)])
GEO[("Regulator_Linear","XC6206P182")] = dict(ref="U", rect=(-2.54,-2.54,2.54,2.54),
    pins=[("3",-5.08,2.54,0),("2",5.08,2.54,180),("1",0,-5.08,90)])
_g=[("GP%d"%k,-15.24,12.7-2.54*k,0) for k in range(10)] + \
   [("GP%d"%k,15.24,12.7-2.54*k,180) for k in list(range(10,16))+list(range(26,30))] + \
   [("3V3",-5.08,-15.24,90),("GND",0,-15.24,90),("VSYS",5.08,-15.24,90)]
GEO[("custom","RP2040-Zero")] = dict(ref="U", rect=(-12.7,-12.7,12.7,15.24), pins=_g)
GEO[("Connector_Generic","Conn_01x02")] = dict(ref="J", rect=(-2.54,-3.81,2.54,1.27),
    pins=[("1",5.08,0,180),("2",5.08,-2.54,180)])
GEO[("Connector_Generic","Conn_01x04")] = dict(ref="J", rect=(-2.54,-8.89,2.54,1.27),
    pins=[(str(k),5.08,-2.54*(k-1),180) for k in range(1,5)])
GEO[("custom","Pogo_PiZero")] = dict(ref="POGO", rect=(-12.7,-26.67,12.7,26.67),
    pins=rect_pins([str(i) for i in range(1,41)], 24.13, -15.24, 15.24))
GEO[("Connector_Generic","Conn_01x30")] = dict(ref="J", rect=(-12.7,-20.32,12.7,20.32),
    pins=rect_pins([str(i) for i in range(1,31)], 17.78, -15.24, 15.24))
GEO[("Connector_Generic","Conn_01x13")] = dict(ref="J", rect=(-12.7,-10.16,12.7,10.16),
    pins=rect_pins([str(i) for i in range(1,14)], 7.62, -15.24, 15.24))
# power symbol: pin an giap tai goc, keo GND tu duoi (lib space Y-up -> xuat hien ben duoi khi mirror)
GEO[("power","GND")] = dict(ref="#PWR", rect=(-1.27,-3.81,1.27,0), pins=[("1",0,0,90)],
    draw=[('line',[0,0,0,-2.54],'none'),('line',[-1.27,-2.54,1.27,-2.54],'none'),
          ('line',[-0.635,-3.30,0.635,-3.30],'none')])
# PWR_FLAG: danh dau GND duoc cap tu module RP2040-Zero (USB) - de ERC biet net co nguon
GEO[("power","PWR_FLAG")] = dict(ref="#FLG", rect=(-1.27,0,1.27,2.54), pins=[("1",0,0,90)],
    draw=[('line',[0,0,0,1.27],'none'),('poly',[0,1.27,-1.016,1.905,0,2.54,1.016,1.905,0,1.27],'none')])

def _f(v):
    s = ("%.2f" % v).rstrip('0').rstrip('.')
    return s if s else "0"
_UUID_NS = [None, 0]
def _uuid_seed(name): _UUID_NS[0] = _uuid.uuid5(_uuid.NAMESPACE_URL, "custom-pi/" + name); _UUID_NS[1] = 0
def _new_uuid():
    # uuid5 tat dinh: chay lai script khong lam doi UUID -> diff sach
    _UUID_NS[1] += 1
    return str(_uuid.uuid5(_UUID_NS[0], str(_UUID_NS[1])))

def emit_libsymbol(key):
    g = GEO[key]; lib, part = key
    # KiCad lib symbol: truc Y NGUOC voi schematic -> pin (dx, dy) trong GEO dat tai
    # (dx, -dy) trong lib space; goc quay cung lat (90<->270).
    AMIR = {0:0, 180:180, 90:270, 270:90}
    L = ['(symbol "%s:%s"'%(lib, part)] + (['\t(power)'] if lib == "power" else []) + [
         '\t(pin_names (offset 0.254))','\t(exclude_from_sim no) (in_bom yes) (on_board yes)',
         '\t(property "Reference" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))))'%(g["ref"],_f(g["rect"][3]+2.54)),
         '\t(property "Value" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))))'%(part,_f(g["rect"][1]-2.54)),
         '\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '\t(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '\t(symbol "%s_0_1"'%part,
         '\t\t(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))'
             %(_f(g["rect"][0]),_f(g["rect"][3]),_f(g["rect"][2]),_f(g["rect"][1]))]
    for d in g.get("draw", []):
        if d[0]=='poly':
            pts=" ".join("(xy %s %s)"%(_f(d[1][i]),_f(d[1][i+1])) for i in range(0,len(d[1]),2))
            L.append('\t\t(polyline (pts %s) (stroke (width 0.254) (type default)) (fill (type %s)))'%(pts,d[2]))
        elif d[0]=='line':
            L.append('\t\t(polyline (pts (xy %s %s) (xy %s %s)) (stroke (width 0.254) (type default)) (fill (type none)))'
                     %(_f(d[1][0]),_f(d[1][1]),_f(d[1][2]),_f(d[1][3])))
        elif d[0]=='circ':
            L.append('\t\t(circle (center %s %s) (radius %s) (stroke (width 0.254) (type default)) (fill (type none)))'
                     %(_f(d[1][0]),_f(d[1][1]),_f(d[1][2])))
    L.append('\t)')
    L.append('\t(symbol "%s_1_1"'%part)
    ptype = {n: t for n, _, t in P[key].pins} if key in P else {}
    for num,dx,dy,ang in g["pins"]:
        t = ptype.get(num, "passive")
        if lib == "power":
            L.append('\t\t(pin %s line (at 0 0 270) (length 0) hide\n\t\t\t(name "%s" (effects (font (size 1.27 1.27))))'
                     '\n\t\t\t(number "1" (effects (font (size 1.27 1.27)))))'
                     % ("power_out" if part == "PWR_FLAG" else "power_in", part))
            continue
        if num[0].isalpha():
            L.append('\t\t(pin %s line (at %s %s %s) (length 2.54)\n\t\t\t(name "%s" (effects (font (size 1.27 1.27))))'
                     '\n\t\t\t(number "%s" (effects (font (size 1.27 1.27)))))'%(t,_f(dx),_f(-dy),_f(AMIR[ang]),num,num))
        else:
            L.append('\t\t(pin %s line (at %s %s %s) (length 2.54)\n\t\t\t(number "%s" (effects (font (size 1.27 1.27)))))'
                     %(t,_f(dx),_f(-dy),_f(AMIR[ang]),num))
    L.append('\t)')
    L.append(')')
    return L

def emit_sch(title, comps, nets, pinnet, placements, wires, no_conns=None, gnd_at=None,
             texts=None, project="RPi-Cyberdeck", flags_at=()):
    comps = {c["ref"]: dict(value=c["value"], fp=c["fp"], lib=c["key"][0], part=c["key"][1]) for c in comps}
    _uuid_seed(title)
    root=_new_uuid()
    L=['(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0")',
       '\t(uuid "%s")'%root, '\t(paper "A3")',
       '\t(title_block (title "%s") (date "%s") (rev "%s") '
       '(comment 1 "sinh tu netlist bang tools/gen_pcb.py - ket noi bang global label"))'%(title, DATE, REV),
       '\t(lib_symbols']
    keys = {(comps[r]["lib"], comps[r]["part"]) for r in placements}
    if gnd_at: keys |= {("power","GND"), ("power","PWR_FLAG")}
    if flags_at: keys |= {("power","PWR_FLAG")}
    for k in sorted(keys):
        for line in emit_libsymbol(k): L.append(line)
    L.append('\t)')
    angmap={0:180,180:0,90:90,270:270}
    for ref,(x,y) in placements.items():
        c=comps[ref]; g=GEO[(c["lib"],c["part"])]
        L.append('\t(symbol (lib_id "%s:%s") (at %s %s 0) (unit 1)'%(c["lib"],c["part"],_f(x),_f(y)))
        L.append('\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
        L.append('\t\t(uuid "%s")'%_new_uuid())
        L.append('\t\t(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))))'%(ref,_f(x-g["rect"][3]-2.54),_f(y)))
        L.append('\t\t(property "Value" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))))'%(c["value"],_f(x),_f(y-g["rect"][1]+2.54)))
        L.append('\t\t(property "Footprint" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))'%(c["fp"],_f(x),_f(y)))
        L.append('\t\t(property "Datasheet" "~" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))'%(_f(x),_f(y)))
        for num,_,_,_ in g["pins"]:
            L.append('\t\t(pin "%s" (uuid "%s"))'%(num,_new_uuid()))
        L.append('\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))'%(project,root,ref))
        L.append('\t)')
        for num,dx,dy,ang in g["pins"]:
            nm = pinnet.get((ref,num))
            if nm is None: continue
            L.append('\t(global_label "%s" (shape input) (at %s %s %s) (effects (font (size 1.27 1.27))) (uuid "%s"))'
                     %(nm,_f(x+dx),_f(y+dy),_f(angmap[ang]),_new_uuid()))
    for tx, ty, tt in (texts or []):
        L.append('\t(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size 1.27 1.27))) (uuid "%s"))'
                 %(tt,_f(tx),_f(ty),_new_uuid()))
    for (x1,y1,x2,y2) in wires:
        L.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))'
                 %(_f(x1),_f(y1),_f(x2),_f(y2),_new_uuid()))
    for ref,pin in (no_conns or []):
        g = GEO[(comps[ref]["lib"], comps[ref]["part"])]
        dx,dy,ang = next(p[1:] for p in g["pins"] if p[0]==pin)
        x,y = placements[ref]
        L.append('\t(no_connect (at %s %s) (uuid "%s"))'%(_f(x+dx),_f(y+dy),_new_uuid()))
    psyms = []
    if gnd_at: psyms += [(gnd_at, "#PWR01", "GND"), (gnd_at, "#FLG01", "PWR_FLAG")]
    psyms += [(xy, "#FLG%02d" % (k + 2), "PWR_FLAG") for k, xy in enumerate(flags_at)]
    for (gx, gy), pref, part in psyms:
        val = part
        if True:
            L.append('\t(symbol (lib_id "power:%s") (at %s %s 0) (unit 1)'%(part,_f(gx),_f(gy)))
            L.append('\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
            L.append('\t\t(uuid "%s")'%_new_uuid())
            L.append('\t\t(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))'%(pref,_f(gx+2.54),_f(gy)))
            L.append('\t\t(property "Value" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))))'
                     %(val,_f(gx),_f(gy+(2.54 if part=="GND" else -3.81))))
            L.append('\t\t(property "Footprint" "" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))'%(_f(gx),_f(gy)))
            L.append('\t\t(property "Datasheet" "~" (at %s %s 0) (effects (font (size 1.27 1.27)) hide))'%(_f(gx),_f(gy)))
            L.append('\t\t(pin "1" (uuid "%s"))'%_new_uuid())
            L.append('\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))'%(project,root,pref))
            L.append('\t)')
    L.append('\t(sheet_instances (path "/" (page "1")))')
    L.append(')')
    return "\n".join(L) + "\n"

U = 1.27  # luoi ket noi KiCad
def sch_placements():
    # moi toa do la boi so cua 1.27mm
    kb_wires = []   # KD noi bang 2 label, khong can wire
    kb_place = {"U1":(40,48),"U2":(39,87),"Q1":(67,87),"R1":(94,79),"R2":(94,87),"R3":(94,94),
                "R4":(94,102),"R5":(94,110),"R6":(94,118),"R7":(94,126),"C1":(118,79),"C2":(118,87),"C3":(118,94),"J4":(142,94),
                "J2":(220,47),"J1":(220,102),"D43":(200,67)}
    kb_wires = []
    for i in range(42):
        col, row = i//6, i%6
        sx, sy = 24+41*col, 146+14*row
        kb_place[f"SW{i+1}"] = (sx,sy); kb_place[f"D{i+1}"] = (sx+17,sy)
    kb_place = {k:(x*U, y*U) for k,(x,y) in kb_place.items()}
    # KD noi bang 2 label (SW.2 va D.1) - khong ke wire de text khong de len day
    kb_texts = [(24*U, 143*U, "Matrix 42 phim - thu tu SW/D = thu tu LAYOUT trong info.json (BB9900-USB-keyboard, MIT)"),
                (200*U, 64*U, "D43 = dome switch trackpad (o 7,5)"),
                (24*U, 180*U, "J1: chua gan net - do continuity flex 9900 roi chay lai gen_pcb.py")]
    cr_place = {"POGO1":(48,86),"JPWR":(118,47),"JI2C":(118,61),"C1":(146,47),
                "J3":(250,96),
                "U1":(118,86),"C2":(102,100),"C3":(146,82),"R1":(146,94),"C4":(146,102),
                "U2":(118,126),"L1":(146,118),"D1":(170,118),"D2":(170,130),"C5":(102,140),
                "C6":(194,118),"R2":(170,140),"R3":(102,148),"JP1":(194,66),"JP2":(194,74)}
    cr_place = {k:(x*U, y*U) for k,(x,y) in cr_place.items()}
    kb_no_conns = [("J1", str(i)) for i in range(1,31)] + [("U1","VSYS"), ("J2","10")]
    cr_no_conns = [("POGO1", p) for p in ("17","20","25","30","34","39")] + \
                  [("J3", str(p)) for p in LCD_NC] + [("U1","4")]
    kb_gnd = tuple(map(lambda v: v*U, (kb_place["C1"][0]/U+4, kb_place["C1"][1]/U)))
    # carrier: GND + PWR_FLAG tai JPWR.2, PWR_FLAG tai JPWR.1 (+5V vao tu IP5306)
    jx, jy = cr_place["JPWR"]
    cr_gnd = (jx + 5.08, jy - 2.54); cr_flags = [(jx + 5.08, jy)]
    return kb_place, kb_wires, cr_place, kb_no_conns, cr_no_conns, kb_gnd, kb_texts, cr_gnd, cr_flags

# ============================ VALIDATE ============================
def parse(s):
    tok = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', s); stack, out = [], None
    for t in tok:
        if t=='(':
            new=[]
            if stack: stack[-1].append(new)
            stack.append(new)
            if out is None: out=new
        elif t==')': stack.pop()
        else: stack[-1].append(t)
    assert not stack, "ngoac le"
    return out
def q(x): return x.strip('"')
def find(x, tag):
    acc=[]
    if isinstance(x,list):
        if x and x[0]==tag: acc.append(x)
        for y in x[1:]: acc.extend(find(y, tag))
    return acc

def validate(root):
    for board, sch, net in (("keyboard", "keyboard.kicad_sch", "keyboard.net"),
                            ("carrier", "carrier.kicad_sch", "carrier.net")):
        comps, libpins, nets = {}, {}, {}
        tree = parse(open(os.path.join(root, board, net)).read())
        sec = {t[0]: t for t in tree[2:]}
        for c in sec['components'][1:]:
            kids = {x[0]: x for x in c[1:] if isinstance(x, list)}
            comps[q(kids['ref'][1])] = dict(value=q(kids['value'][1]), fp=q(kids['footprint'][1]),
                lib=q(kids['libsource'][1][1]), part=q(kids['libsource'][2][1]))
        for lp in sec['libparts'][1:]:
            pl=[x for x in lp if isinstance(x,list) and x[0]=='pins'][0]
            libpins[(q(lp[1][1]),q(lp[2][1]))]=[q(x[1][1]) for x in pl[1:]]
        for n in sec['nets'][1:]:
            nets[q(n[2][1])]=[(q(nd[1][1]),q(nd[2][1])) for nd in n[3:] if isinstance(nd,list)]
        pnet = {}
        for name, nodes in nets.items():
            for r,p in nodes:
                assert (r,p) not in pnet, "%s: %s.%s nam tren 2 net (%s, %s)"%(board,r,p,pnet[(r,p)],name)
                pnet[(r,p)] = name
                assert r in comps, "%s: node %s.%s - ref khong ton tai"%(board,r,p)
                assert p in libpins[(comps[r]["lib"],comps[r]["part"])], \
                    "%s: node %s.%s - chan khong co trong libpart"%(board,r,p)
        lone = sorted(n for n, nodes in nets.items() if len(nodes) < 2)
        stree = parse(open(os.path.join(root, board, sch)).read())
        uitems=[x for x in stree[1:] if isinstance(x,list) and x[0]=='uuid']
        assert len(uitems)==1
        labels=[]; wires=0; by_ref={}; label_at=[]
        for item in stree:
            if not isinstance(item,list): continue
            if item[0]=='global_label':
                labels.append(q(item[1]))
                at=[x for x in item if isinstance(x,list) and x[0]=='at'][0]
                label_at.append((q(item[1]), (round(float(at[1]),2), round(float(at[2]),2))))
            elif item[0]=='wire': wires+=1
            elif item[0]=='symbol':
                props={q(x[1]):q(x[2]) for x in item[1:] if isinstance(x,list) and x[0]=='property'}
                by_ref[props["Reference"]]=item
        assert wires == 0, (board, wires)
        real = {r:i for r,i in by_ref.items() if not r.startswith("#")}
        assert set(real)==set(comps), board
        for ref,item in real.items():
            kids={x[0]:x for x in item[1:] if isinstance(x,list)}
            props={q(x[1]):q(x[2]) for x in item[1:] if isinstance(x,list) and x[0]=='property'}
            assert props["Footprint"]==comps[ref]["fp"] and props["Value"]==comps[ref]["value"], ref
            assert q(kids['lib_id'][1])=="%s:%s"%(comps[ref]["lib"],comps[ref]["part"]), ref
            assert {q(x[1]) for x in item[1:] if isinstance(x,list) and x[0]=='pin'}==set(libpins[(comps[ref]["lib"],comps[ref]["part"])]), ref
            paths=find(item,'path')
            assert len(paths)==1 and q(paths[0][1])=="/"+q(uitems[0][1]), ref
        assert not [l for l in labels if l not in nets], board+": label le"
        assert not [n for n in nets if n not in set(labels)], board+": net thieu label"
        # label phai nam DUNG dau chan cua node tuong ung (bat loi mirror Y / label lech chan)
        # toa do chan doc tu lib_symbols TRONG file .kicad_sch (lib space Y-up) -> schematic
        # (Y-down): (sx + x, sy - y), dung nhu KiCad tinh - khong dung GEO de khong tu-xac-nhan.
        libsym = {}
        for ls in [x for x in stree if isinstance(x,list) and x[0]=='lib_symbols'][0][1:]:
            pins = {}
            for pn in find(ls, 'pin'):
                at=[x for x in pn if isinstance(x,list) and x[0]=='at'][0]
                num=[x for x in pn if isinstance(x,list) and x[0]=='number'][0]
                pins[q(num[1])] = (float(at[1]), float(at[2]))
            libsym[q(ls[1])] = pins
        pinpos = {}
        for ref,item in real.items():
            at=[x for x in item if isinstance(x,list) and x[0]=='at'][0]
            assert float(at[3])==0, ref+": validator chi ho tro symbol khong xoay"
            sx, sy = float(at[1]), float(at[2])
            for num,(lx,ly) in libsym[q([x for x in item if isinstance(x,list) and x[0]=='lib_id'][0][1])].items():
                pinpos[(round(sx+lx,2), round(sy-ly,2))] = (ref, num)
        labelled = set()
        for name, xy in label_at:
            assert xy in pinpos, "%s: label %s tai %s khong cham chan nao"%(board,name,xy)
            rp = pinpos[xy]
            assert pnet.get(rp)==name, "%s: label %s dat tren %s.%s nhung netlist = %s"%(board,name,rp[0],rp[1],pnet.get(rp))
            labelled.add(rp)
        missing = set(pnet) - labelled
        assert not missing, "%s: node khong co label: %s"%(board, sorted(missing)[:5])
        # domain checks
        if board=="keyboard":
            assert ("J2","4") in nets["+3V3"], "J2.4 phai thuoc +3V3"
            assert ("J2","13") in nets["GND"], "J2.13 SHTDWN phai noi GND"
            assert all(f"ROW{i}" in nets for i in range(8)) and all(f"COL{i}" in nets for i in range(7))
            assert "J3" not in comps, "J3 da bi loai"
            # COL2ROW: dong tu COL qua SW -> anode (pin 2) -> cathode (pin 1, pad 1 = vach) -> ROW
            for d in [r for r in comps if re.fullmatch(r"D\d+", r)]:
                assert pnet[(d,"1")].startswith("ROW") and pnet[(d,"2")].startswith("KD"), \
                    d+": cathode (pin 1) phai o ROW, anode (pin 2) o KD"
            for nm in ("TP_SDA","TP_SCL","TP_RST","TP_BL","KBD_BL"):
                gp = [p for r,p in nets[nm] if r=="U1"]
                assert len(gp)==1 and gp[0] in EDGE and gp[0]!="GP16", nm+": phai vao dung 1 chan edge U1"
            assert [p for r,p in nets["TP_SDA"] if r=="U1"]==["GP26"] and \
                   [p for r,p in nets["TP_SCL"] if r=="U1"]==["GP27"], "I2C trackpad phai la I2C1 GP26/GP27"
            assert not lone, "keyboard: net 1 node: %s"%lone
        else:
            assert len(nets["GND"])>=5
            assert all(f"GPIO{b}" in nets for b in range(28)), "carrier phai mang du GPIO0-27 (DPI dung 24/25)"
            assert len(nets["GPIO10"])==2 and len(nets["GPIO11"])==2, "JI2C phai noi pogo GPIO10/11"
            # panel: moi chan DPI cua overlay phai toi dung chan J3
            want = {**{str(k): f"GPIO{v}" for k, v in LCD_FIXED.items()},
                    **{str(k): f"GPIO{v}" for k, v in LCD_DATA.items()}}
            for pin, nm in want.items():
                assert pnet.get(("J3", pin)) == nm, "J3.%s phai = %s"%(pin, nm)
            assert sorted(int(p) for p in want if int(p) >= 16) == list(range(16, 34))
            dpi = {f"GPIO{b}" for b in DPI_BCM}
            assert dpi <= {pnet.get(("J3", p)) for p in want}, "thieu chan DPI tren J3"
            assert pnet.get(("J3","1")) == "VLED" and pnet.get(("J3","5")) == "+3V3_LCD"
            assert pnet.get(("J3","2")) == pnet.get(("J3","3")) == "LED_FB"
            assert ("U2","4") in nets["GPIO19"], "backlight EN phai = GPIO19"
            assert not lone, "carrier: net 1 node: %s"%lone
        print("[%s] comps=%d nets=%d labels=%d wires=%d OK"%(board,len(comps),len(nets),len(labels),wires))

def main():
    check_only = "--check" in sys.argv
    if not check_only:
        (kb, cr) = build()
        kb_comps, kb_nets = kb; cr_comps, cr_nets = cr
        os.makedirs(os.path.join(ROOT,"keyboard"), exist_ok=True)
        os.makedirs(os.path.join(ROOT,"carrier"), exist_ok=True)
        open(os.path.join(ROOT,"keyboard","keyboard.net"),"w").write(
            emit_netlist(kb_comps, kb_nets, "hardware/keyboard/keyboard.net"))
        open(os.path.join(ROOT,"carrier","carrier.net"),"w").write(
            emit_netlist(cr_comps, cr_nets, "hardware/carrier/carrier.net"))
        kbp, kbw, crp, kbn, crn, kbg, kbt, crg, crf = sch_placements()
        kbpn = {}
        for name, nodes in kb_nets.items():
            for r, p, _ in nodes: kbpn[(r,p)] = name
        crpn = {}
        for name, nodes in cr_nets.items():
            for r, p, _ in nodes: crpn[(r,p)] = name
        open(os.path.join(ROOT,"keyboard","keyboard.kicad_sch"),"w").write(
            emit_sch("RPi-Cyberdeck keyboard (BB9900 + trackpad A320)", kb_comps, kb_nets, kbpn, kbp, kbw,
                     no_conns=kbn, gnd_at=kbg, texts=kbt))
        open(os.path.join(ROOT,"carrier","carrier.kicad_sch"),"w").write(
            emit_sch("RPi-Cyberdeck pogo carrier (Pi Zero 2 W)", cr_comps, cr_nets, crpn, crp, [],
                     no_conns=crn, gnd_at=crg, flags_at=crf))
    validate(ROOT)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
