"""Single source of truth for the Scout power-monitor board.

Both the schematic and the PCB are generated from PARTS and the per-pad nets
below, so they cannot drift apart.  Board coordinates are KiCad mm, y down,
origin at the top-left board corner.
"""
import uuid

BOARD_W = 85.0
BOARD_H = 80.0
NS = uuid.UUID("6b0d3c1e-6a0c-4f2e-9a49-5c0a7e9b1f00")


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


LIB = "/usr/share/kicad/footprints"
LOCAL = "scout_power"  # local footprint lib nickname (kicad/scout_power.pretty)

# BluePill Plus header map: pad -> STM32 pin name (pads 1-20 top row, 21-40 bottom
# row, both numbered from the USB-C end).
BP_TOP = ["5V", "G", "3V3", "R", "B11", "B10", "B1", "B0", "A7", "A6",
          "A5", "A4", "A3", "A2", "A1", "A0", "C15", "C14", "C13", "VB"]
BP_BOT = ["B12", "B13", "B14", "B15", "A8", "A9", "A10", "A11", "A12", "A15",
          "B3", "B4", "B5", "B6", "B7", "B8", "B9", "5V", "G", "3V3"]
BP_PINS = {str(i + 1): n for i, n in enumerate(BP_TOP + BP_BOT)}


def bp(name):
    """BluePill pad numbers for an STM32 pin name (5V/G/3V3 appear twice)."""
    return [p for p, n in BP_PINS.items() if n == name]


# fmt: off
# ref: (value, footprint lib, footprint name, (x, y), rotation, {pad: net}, extra)
PARTS = {}


def part(ref, value, lib, fp, pos, rot, pads, sym, mpn="", note="", dnp=False):
    PARTS[ref] = dict(ref=ref, value=value, lib=lib, fp=fp, pos=pos, rot=rot,
                      pads=pads, sym=sym, mpn=mpn, note=note, dnp=dnp)


R_FP = ("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal")
C_FP = ("Capacitor_THT", "C_Disc_D3.0mm_W1.6mm_P2.50mm")
CP_FP = ("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm")
TB3 = ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal")


def R(ref, val, pos, rot, a, b, **kw):
    part(ref, val, *R_FP, pos, rot, {"1": a, "2": b}, "Device:R",
         mpn=kw.pop("mpn", f"{val} 1% 1/4W metal film axial"), **kw)


def C(ref, val, pos, rot, a, b, **kw):
    part(ref, val, *C_FP, pos, rot, {"1": a, "2": b}, "Device:C",
         mpn=kw.pop("mpn", f"{val} 50V ceramic disc/MLCC, 2.5mm pitch"), **kw)


# ---------------------------------------------------------------- modules
# Pololu ACS37100 carriers: current side overhangs the top board edge.
SENS_PADS = lambda out, vref, flt: {
    "1": vref, "2": flt, "3": out, "4": "+3V3", "5": "GND", "6": "", "7": "GND"}
part("U2", "Pololu 5477 ±50A (12V/BAT)", LOCAL, "Pololu_ACS37100_Compact_Overhang",
     (22.0, 0.0), 0, SENS_PADS("I12_RAW", "R12_RAW", "FLT12"), "Connector_Generic:Conn_01x07",
     mpn="Pololu #5477 ACS37100LMATR-050B3 carrier", note="solder 1x7 male header, M2 standoffs")
part("U3", "Pololu 5476 ±25A (5V)", LOCAL, "Pololu_ACS37100_Compact_Overhang",
     (63.0, 0.0), 0, SENS_PADS("I5_RAW", "R5_RAW", "FLT5"), "Connector_Generic:Conn_01x07",
     mpn="Pololu #5476 ACS37100LMATR-025B3 carrier", note="solder 1x7 male header, M2 standoffs")

bp_nets = {}
for p, n in BP_PINS.items():
    bp_nets[p] = {"5V": "+5V", "G": "GND", "3V3": "+3V3"}.get(n, "")
bp_nets.update({
    bp("A1")[0]: "I12_ADC", bp("A2")[0]: "R12_ADC",
    bp("A3")[0]: "I5_ADC", bp("A4")[0]: "R5_ADC",
    bp("A5")[0]: "VBAT_ADC", bp("A6")[0]: "V5_ADC",
    bp("A7")[0]: "SPARE_PA7", bp("B0")[0]: "SPARE_PB0", bp("B1")[0]: "SPARE_PB1",
    bp("B12")[0]: "FLT12", bp("B13")[0]: "FLT5",
    bp("B6")[0]: "SCL", bp("B7")[0]: "SDA",
    bp("B8")[0]: "CAN_RX", bp("B9")[0]: "CAN_TX",
    bp("A9")[0]: "UART_TX", bp("A10")[0]: "UART_RX",
})
part("U1", "WeAct BluePill Plus STM32F103C8", LOCAL, "WeAct_BluePill_Plus",
     (1.6, 32.0), 0, bp_nets, "Connector_Generic:Conn_02x20_Top_Bottom",
     mpn="WeAct BluePill Plus (STM32F103C8T6)", note="2x 1x20 female header 2.54mm")

part("U4", "Matek Micro BEC 5V", LOCAL, "Matek_MicroBEC_Flat",
     (47.0, 54.0), 0, {"1": "+5V", "2": "GND", "3": "GND", "4": "VIN_BEC"},
     "Connector_Generic:Conn_01x04", mpn="MATEKSYS Micro BEC 6-30V to 5V/9V-ADJ",
     note="lies flat COMPONENT SIDE UP; leave 9V pad OPEN; 1x4 male header through castellations")

part("U5", "WCMCU-230 SN65HVD230", LOCAL, "WCMCU230_Flat",
     (79.0, 42.7), 0,
     {"1": "+3V3", "2": "GND", "3": "CAN_TX", "4": "CAN_RX", "5": "CANH", "6": "CANL"},
     "Connector_Generic:Conn_01x06", mpn="WCMCU-230 SN65HVD230 module",
     note="lies flat LABEL SIDE UP on 1x6 header; module labels must match board silk; remove module 120R unless bus end")

# ---------------------------------------------------------------- power
part("J1", "BAT / 5V sense", *TB3, (11.0, 74.5), 0,
     {"1": "BAT+", "2": "GND", "3": "SNS_5V"}, "Connector:Screw_Terminal_01x03",
     mpn="KF128-5.08-3P screw terminal")
part("D2", "P6KE18A", "Diode_THT", "D_DO-15_P10.16mm_Horizontal", (16.0, 66.5), 0,
     {"1": "BAT+", "2": "GND"}, "Device:D_TVS", mpn="P6KE18A 600W TVS DO-15")
part("D1", "1N5819", "Diode_THT", "D_DO-41_SOD81_P10.16mm_Horizontal", (16.0, 62.5), 0,
     {"2": "BAT+", "1": "VIN_F"}, "Device:D_Schottky", mpn="1N5819 40V 1A Schottky DO-41")
part("F1", "PTC 0.5A", "Fuse", "Fuse_Bourns_MF-RHT050", (18.0, 57.0), 0,
     {"1": "VIN_F", "2": "VIN_BEC"}, "Device:Polyfuse", mpn="RXEF050 / MF-R050 0.5A radial PTC")
part("C10", "47u 35V", *CP_FP, (66.5, 65.0), 0, {"1": "VIN_BEC", "2": "GND"},
     "Device:C_Polarized", mpn="47uF 35V electrolytic 6.3mm 2.5mm pitch")
part("C11", "47u 16V", *CP_FP, (66.5, 51.5), 0, {"1": "+5V", "2": "GND"},
     "Device:C_Polarized", mpn="47uF 16V electrolytic 6.3mm 2.5mm pitch")

# ---------------------------------------------------------------- voltage sense
# BAT: 68k/12k -> 22V FS, Thevenin 10.2k, 10nF -> tau 102us
R("R1", "68k", (30.0, 54.0), 0, "BAT+", "VBAT_ADC")
R("R2", "12k", (30.0, 58.0), 0, "VBAT_ADC", "GND")
C("C1", "10n", (41.0, 56.0), 0, "VBAT_ADC", "GND")
# 5V: 10k/10k (Thevenin 5k) + 4.7k series = 9.7k, 10nF -> tau 97us
R("R3", "10k", (30.0, 62.0), 0, "SNS_5V", "V5_DIV")
R("R4", "10k", (30.0, 66.0), 0, "V5_DIV", "GND")
R("R5", "4.7k", (30.0, 70.0), 0, "V5_DIV", "V5_ADC")
C("C2", "10n", (41.0, 64.0), 0, "V5_ADC", "GND")

# ---------------------------------------------------------------- current sense filters
# 10k + 10nF -> tau 100us, matched to the voltage channels
R("R6", "10k", (11.0, 19.5), 0, "I12_RAW", "I12_ADC")
R("R7", "10k", (11.0, 23.5), 0, "R12_RAW", "R12_ADC")
C("C3", "10n", (22.0, 19.5), 0, "I12_ADC", "GND")
C("C4", "10n", (22.0, 23.5), 0, "R12_ADC", "GND")
C("C7", "100n", (27.0, 19.5), 0, "+3V3", "GND")
R("R8", "10k", (45.0, 19.5), 0, "I5_RAW", "I5_ADC")
R("R9", "10k", (45.0, 23.5), 0, "R5_RAW", "R5_ADC")
C("C5", "10n", (56.0, 19.5), 0, "I5_ADC", "GND")
C("C6", "10n", (56.0, 23.5), 0, "R5_ADC", "GND")
C("C8", "100n", (61.0, 19.5), 0, "+3V3", "GND")

# ---------------------------------------------------------------- CAN
part("J3", "CAN A", *TB3, (48.0, 74.5), 0, {"1": "CANH", "2": "CANL", "3": "GND"},
     "Connector:Screw_Terminal_01x03", mpn="KF128-5.08-3P screw terminal")
part("J4", "CAN B", *TB3, (65.0, 74.5), 0, {"1": "CANH", "2": "CANL", "3": "GND"},
     "Connector:Screw_Terminal_01x03", mpn="KF128-5.08-3P screw terminal")
R("R10", "120", (66.0, 60.0), 0, "CANH", "TERM")
part("J5", "TERM", "Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical",
     (80.0, 51.0), 0, {"1": "TERM", "2": "CANL"}, "Connector_Generic:Conn_01x02",
     mpn="1x2 male header + jumper", note="fit jumper only at a bus end")
C("C9", "100n", (75.5, 47.5), 0, "+3V3", "GND")

# ---------------------------------------------------------------- headers
part("J6", "OLED", "Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical",
     (38.0, 13.5), 90, {"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"},
     "Connector_Generic:Conn_01x04", mpn="1x4 male header", note="jumper wires to 0.96in I2C OLED")
part("J7", "SPARE", "Connector_PinHeader_2.54mm", "PinHeader_1x05_P2.54mm_Vertical",
     (37.0, 4.5), 90,
     {"1": "GND", "2": "+3V3", "3": "SPARE_PA7", "4": "SPARE_PB0", "5": "SPARE_PB1"},
     "Connector_Generic:Conn_01x05", mpn="1x5 male header")
part("J8", "UART", "Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical",
     (38.0, 9.0), 90, {"1": "GND", "2": "UART_TX", "3": "UART_RX"},
     "Connector_Generic:Conn_01x03", mpn="1x3 male header", note="PA9 TX / PA10 RX, serial bootloader")

for i, (x, y) in enumerate([(4.0, 4.0), (81.0, 4.0), (4.0, 76.0), (81.0, 60.0)]):
    part(f"H{i+1}", "M3", "MountingHole", "MountingHole_3.2mm_M3", (x, y), 0, {},
         "Mechanical:MountingHole")
# fmt: on


def nets():
    s = set()
    for p in PARTS.values():
        s.update(n for n in p["pads"].values() if n)
    return sorted(s)
