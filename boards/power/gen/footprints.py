"""Writes the custom footprints into kicad/scout_power.pretty."""
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "kicad", "scout_power.pretty")


def font(h=1.0, t=0.15):
    return f'(effects (font (size {h} {h}) (thickness {t})))'


class FP:
    def __init__(self, name, descr):
        self.name, self.items = name, []
        self.descr = descr

    def text(self, kind, txt, x, y, layer, h=1.0, rot=0):
        self.items.append(f'(fp_text {kind} "{txt}" (at {x:.3f} {y:.3f} {rot}) (layer "{layer}") {font(h, h*0.15)})')

    def line(self, x1, y1, x2, y2, layer, w=0.12):
        self.items.append(f'(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
                          f'(stroke (width {w}) (type solid)) (layer "{layer}"))')

    def rect(self, x1, y1, x2, y2, layer, w=0.12):
        self.items.append(f'(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
                          f'(stroke (width {w}) (type solid)) (fill none) (layer "{layer}"))')

    def pad(self, num, x, y, shape="circle", size=1.7, drill=1.0):
        self.items.append(f'(pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size} {size}) '
                          f'(drill {drill}) (layers "*.Cu" "*.Mask"))')

    def npth(self, x, y, d):
        self.items.append(f'(pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {d} {d}) '
                          f'(drill {d}) (layers "*.Cu" "*.Mask"))')

    def write(self):
        os.makedirs(OUT, exist_ok=True)
        body = "\n  ".join(self.items)
        with open(os.path.join(OUT, self.name + ".kicad_mod"), "w") as f:
            f.write(f'(footprint "{self.name}" (version 20221018) (generator scout_gen)\n'
                    f'  (layer "F.Cu")\n  (descr "{self.descr}")\n  (attr through_hole)\n  {body}\n)\n')


def pololu():
    """ACS37100 compact carrier, chip side up, current end overhanging the board edge.

    Pololu top-view coords (cx along 27.94 edge, header at cx=26.42; cy up) map to
    footprint coords X = cy - 10.16, Y = cx - 13.0.  Y=0 is the PCB edge.
    """
    f = FP("Pololu_ACS37100_Compact_Overhang",
           "Pololu 5476/5477 ACS37100 compact carrier; IP side overhangs board edge at Y=0")
    names = ["VREF", "FLT", "OUT", "VDD", "GND", "VOC", "GND"]
    for i, n in enumerate(names):
        cy = 17.78 - 2.54 * i
        X, Y = cy - 10.16, 26.42 - 13.0
        f.pad(str(i + 1), X, Y, "rect" if n == "GND" else "circle")
        f.text("user", n, X, Y + 3.0, "F.SilkS", 0.7, 90)
    for cx in (15.24, 22.86):
        for cy in (2.54, 17.78):
            f.npth(cy - 10.16, cx - 13.0, 2.2)
    # full carrier on fab, on-board part on silk
    f.rect(-10.16, -13.0, 10.16, 14.94, "F.Fab", 0.1)
    f.line(-10.16, 0.6, -10.16, 14.94, "F.SilkS")
    f.line(10.16, 0.6, 10.16, 14.94, "F.SilkS")
    f.line(-10.16, 14.94, 10.16, 14.94, "F.SilkS")
    f.rect(-10.4, 0.0, 10.4, 15.2, "F.CrtYd", 0.05)
    f.text("reference", "REF**", 0, 4.6, "F.SilkS")
    f.text("value", "ACS37100", 0, -6.0, "F.Fab")
    f.text("user", "IP -> overhang", 0, 1.3, "F.SilkS", 0.7)
    f.write()


def bluepill():
    f = FP("WeAct_BluePill_Plus",
           "WeAct BluePill Plus, 2x 1x20 at 2.54mm, rows 15.24mm apart; pad 1 = 5V at USB-C end")
    for i in range(20):
        f.pad(str(i + 1), 2.54 * i, 0.0, "rect" if i == 0 else "circle")
        f.pad(str(i + 21), 2.54 * i, 15.24, "rect" if i == 0 else "circle")
    x0, x1 = -1.43, 48.26 + 3.12
    y0 = 7.62 - 20.78 / 2
    y1 = 7.62 + 20.78 / 2
    f.rect(x0, y0, x1, y1, "F.SilkS")
    f.rect(x0, y0, x1, y1, "F.Fab", 0.1)
    f.rect(x1, 1.5, x1 + 8.5, 13.7, "F.Fab", 0.1)  # SWD right-angle header
    f.rect(x0 - 0.25, y0 - 0.25, x1 + 8.75, y1 + 0.25, "F.CrtYd", 0.05)
    f.text("user", "USB-C", x0 + 2.5, 7.62, "F.SilkS", 1.0)
    f.text("user", "SWD", x1 + 3.5, 7.62, "F.Fab", 1.0)
    f.text("reference", "REF**", 24.0, 5.0, "F.SilkS")
    f.text("value", "BluePill Plus", 24.0, 10.0, "F.Fab")
    f.write()


def header_module(name, descr, labels, body_w, body_h):
    f = FP(name, descr)
    for i, n in enumerate(labels):
        f.pad(str(i + 1), 0, 2.54 * i, "rect" if i == 0 else "circle")
        f.text("user", n, -2.6, 2.54 * i, "F.SilkS", 0.8)
    L = 2.54 * (len(labels) - 1)
    f.rect(-1.27, -1.27, 1.27, L + 1.27, "F.SilkS")
    f.rect(-body_w / 2, -1.6, body_w / 2, L + 1.6, "F.Fab", 0.1)
    f.rect(-4.5, -1.8, max(1.8, body_w / 2 + 0.2), L + 1.8, "F.CrtYd", 0.05)
    f.text("reference", "REF**", 0, -2.6, "F.SilkS")
    f.text("value", name, 0, L + 2.6, "F.Fab")
    f.write()


def matek_bec():
    """Matek Micro BEC lying flat, COMPONENT side up (9V pad visible), body to +X.

    10.2 x 14 mm, castellations on a 10.2 mm edge, 1x4 header pins through them.
    Component side up with pads on the left edge: OUT at the top, IN at the bottom.
    """
    f = FP("Matek_MicroBEC_Flat", "Matek Micro BEC flat, component side up, OUT GND GND IN, 10x14mm")
    labels = ["OUT", "GND", "GND", "IN"]
    for i, n in enumerate(labels):
        f.pad(str(i + 1), 0, 2.54 * i, "rect" if i == 0 else "circle")
        f.text("user", n, 3.2, 2.54 * i, "F.SilkS", 0.8)
    x0, x1 = -0.6, 13.4
    y0, y1 = 3.81 - 5.1, 3.81 + 5.1
    f.rect(x0, y0, x1, y1, "F.SilkS")
    f.rect(x0, y0, x1, y1, "F.Fab", 0.1)
    f.rect(-1.2, y0 - 0.25, x1 + 0.25, y1 + 0.25, "F.CrtYd", 0.05)
    f.text("user", "PARTS UP", 8.8, 2.0, "F.SilkS", 0.8)
    f.text("reference", "REF**", 8.8, 4.5, "F.SilkS")
    f.text("value", "Matek BEC", 8.8, 6.5, "F.Fab")
    f.write()


def wcmcu230():
    """WCMCU-230 lying flat, LABEL side up (SN65HVD230 chip faces down), body to -X.

    Module 14.65 (along pins) x 16.31 mm, pin centres 1.0 mm from the edge.  Seen label
    side up with the body to the left of the pin row, 3V3 is at the BOTTOM and CANL at
    the top, so pad 1 is at the origin and pads run toward -Y.
    """
    f = FP("WCMCU230_Flat", "WCMCU-230 (SN65HVD230) flat, label side up, 1x6 2.54mm, 14.65x16.31mm")
    labels = ["3V3", "GND", "CTX", "CRX", "CANH", "CANL"]
    for i, n in enumerate(labels):
        f.pad(str(i + 1), 0, -2.54 * i, "rect" if i == 0 else "circle")
        f.text("user", n, -3.0, -2.54 * i, "F.SilkS", 0.8)
    x0, x1 = -(16.31 - 1.0), 1.0
    y0, y1 = -(12.7 + 0.975), 0.975
    f.rect(x0, y0, x1, y1, "F.SilkS")
    f.rect(x0, y0, x1, y1, "F.Fab", 0.1)
    f.rect(x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, "F.CrtYd", 0.05)
    f.text("user", "LABEL SIDE UP", -9.5, -9.0, "F.SilkS", 0.8)
    f.text("reference", "REF**", -9.5, -4.5, "F.SilkS")
    f.text("value", "WCMCU-230", -9.5, -6.5, "F.Fab")
    f.write()


if __name__ == "__main__":
    pololu()
    bluepill()
    matek_bec()
    wcmcu230()
    print("footprints written to", os.path.abspath(OUT))
