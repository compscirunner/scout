// Scout power monitor: DIN-rail enclosure (base + lid), 3D-printable (PETG recommended).
// Units: mm.  Board coordinates (KiCad, y down) are mapped with by() below.
//
//   openscad -D 'part="base"' -o base.stl scout_power_enclosure.scad
//   openscad -D 'part="lid"'  -o lid.stl  scout_power_enclosure.scad
//
// Orientation on the rail: high-current lugs (sensor carriers) face UP,
// screw terminals (battery sense, CAN) face DOWN, rail runs left-right.

part = "assembly";          // base | lid | assembly

$fn = 48;

// ---------------- board
bw = 85;  bh = 80;  bt = 1.6;
clr = 1.0;                  // board-to-wall gap
top_space = 30;             // room above board edge for carrier overhang + ring lugs
standoff_h = 6;             // board underside above floor (THT leads)
above_board = 26;           // tallest part above board top (WCMCU-230 standing)

// ---------------- shell
wall = 2.4;  floor_t = 3;  lid_t = 2.5;
col_r = 4.5;  col_off = 2.2;           // lid-screw columns in the outer corners
inner_x = bw + 2*clr;
inner_y = bh + 2*clr + top_space;
inner_z = standoff_h + bt + above_board;
lip = 1.5;

// board origin (KiCad 0,0 = top-left) inside the cavity
bx0 = clr;  by0 = clr;               // bottom edge of board in scad y
function by(y) = by0 + (bh - y);     // KiCad y-down -> scad y-up
function bxp(x) = bx0 + x;

mount_holes = [[4,4],[81,4],[4,76],[81,60]];

// ---------------- BluePill USB-C (left wall)
// BluePill rows at KiCad y=32 / 47.24, USB-C flush with the PCB's left edge.
header_stack = 11;          // female socket 8.5 + male header plastic 2.5
usb_y = by(32 + 7.62);
usb_z = standoff_h + bt + header_stack + 1.6 + 1.6;   // receptacle centre above floor
usb_cut = [13.5, 7.5];      // fits a typical USB-C plug overmould

// ---------------- openings
// sensor carriers: M4 current lugs at KiCad y = -8.8, x = cx +/- 5.72
carriers_x = [22, 63];
lug_hole_d = 10;            // fits 8 AWG cable with insulation
// screw terminals: pin-1 x positions, 3 positions @5.08, wire entry faces board bottom edge
terminals = [[11,"BAT GND 5V"],[48,"CAN A"],[65,"CAN B"]];

// ---------------- OLED (0.96in SSD1306/SSD1315 128x64, 4-pin I2C)
oled_pcb = [27.3, 27.8];
oled_holes = [23.5, 23.8];  // M2 hole spacing — CHECK against your module
oled_win = [24, 13];        // visible window
oled_win_off = 2.5;         // window centre above PCB centre (glass sits toward the top)
oled_c = [bxp(42.5), by(40)];   // centre of module on lid (over the BluePill)
oled_gap = 1.0;             // glass-to-lid gap

// ---------------- DIN rail (EN 60715 35x7.5)
rail_c = inner_y/2;         // rail centre line (scad y, cavity coords)

module rbox(x, y, z, r) {
    hull() for (i=[r, x-r], j=[r, y-r]) translate([i, j, 0]) cylinder(r=r, h=z);
}

module outer_shape(h) {
    // 2.4 mm walls; the lid-screw columns bulge out at the four corners
    translate([-wall, -wall, 0]) rbox(inner_x + 2*wall, inner_y + 2*wall, h, 2);
    for (p = corner_cols()) translate(p) cylinder(r=col_r, h=h);
}

function corner_cols() = [[-col_off, -col_off], [inner_x+col_off, -col_off],
                          [-col_off, inner_y+col_off], [inner_x+col_off, inner_y+col_off]];

lug_z = standoff_h + bt + 6;  // cable-hole centre height above floor

module base() {
    difference() {
        union() {
            difference() {
                translate([0, 0, -floor_t]) outer_shape(floor_t + inner_z);
                // cavity minus corner columns
                difference() {
                    cube([inner_x, inner_y, inner_z + 1]);
                    for (p = corner_cols()) translate(p) cylinder(r=col_r, h=inner_z + 2);
                }
            }
            // board standoffs
            for (h = mount_holes) translate([bxp(h[0]), by(h[1]), 0])
                cylinder(d=7, h=standoff_h);
        }
        // M3 self-tap holes in standoffs and lid columns
        for (h = mount_holes) translate([bxp(h[0]), by(h[1]), -1]) cylinder(d=2.6, h=standoff_h + 2);
        for (p = corner_cols()) translate([p[0], p[1], inner_z - 12]) cylinder(d=2.6, h=13);
        // top wall: cable holes for the 4 high-current lugs
        for (cx = carriers_x, s = [-1, 1])
            translate([bxp(cx + s*5.72), inner_y - 1, lug_z]) rotate([-90, 0, 0]) cylinder(d=lug_hole_d, h=wall + 3);
        // left wall: USB-C cutout (rounded slot)
        translate([-wall - 1, usb_y, usb_z]) rotate([0, 90, 0])
            hull() for (s = [-1, 1]) translate([0, s*(usb_cut[0] - usb_cut[1])/2, 0]) cylinder(d=usb_cut[1], h=wall + 1.5);
        // engraved wiring labels on the top wall (outside face)
        // IP+ (x+5.72) = supply side, IP- (x-5.72) = load side; current flows IN -> OUT
        for (i = [0:1]) {
            cx = carriers_x[i];
            for (e = [[cx + 5.72, "IN"], [cx - 5.72, "OUT"]])
                translate([bxp(e[0]), inner_y + wall - 0.7, lug_z + lug_hole_d/2 + 1.5]) rotate([90, 0, 180])
                    linear_extrude(1) text(e[1], size=2.6, halign="center");
            translate([bxp(cx), inner_y + wall - 0.7, lug_z + lug_hole_d/2 + 6.5]) rotate([90, 0, 180])
                linear_extrude(1) text(i == 0 ? "12V / BAT" : "5V RAIL", size=3.2, halign="center");
        }
        translate([-wall + 0.7, usb_y, usb_z + usb_cut[1]/2 + 2.5]) rotate([90, 0, -90])
            linear_extrude(1) text("USB", size=3.2, halign="center");
        // bottom wall: wire-entry slots for screw terminals
        for (t = terminals)
            translate([bxp(t[0]) - 3.5, -wall - 1, standoff_h + bt - 1]) cube([10.16 + 7, wall + 2, 10]);
        // floor: label
        translate([inner_x/2, inner_y - 8, -0.6]) linear_extrude(1)
            text("SCOUT PWR", size=5, halign="center", valign="center");
    }
    translate([0, 0, -floor_t]) din_clip();
}

module din_clip() {
    // Fixed hooks catch the upper rail flange; a cantilever latch snaps over the lower one.
    // All features hang below the floor (z < 0 here = behind the enclosure).
    flange = 1.0; tol = 0.3;
    top_edge = rail_c + 17.5; bot_edge = rail_c - 17.5;
    lip_z0 = -(flange + tol); lip_t = 1.4;
    for (x = [inner_x*0.25, inner_x*0.75]) {
        translate([x - 7, top_edge + tol, lip_z0 - lip_t]) cube([14, 3, -lip_z0 + lip_t]);
        translate([x - 7, top_edge - 1.8, lip_z0 - lip_t]) cube([14, 1.8 + tol + 3, lip_t]);
    }
    // latch: beam along x, anchored at both ends' outer blocks, tooth in the middle,
    // flexes in -y.  Pull tab sticks out past the bottom wall for a screwdriver.
    beam_w = 1.8; L = 50; x0 = inner_x/2 - L/2;
    yb = bot_edge - tol;                 // tooth contact face
    for (x = [x0 - 6, x0 + L]) translate([x, yb - beam_w - 4, lip_z0 - lip_t - 0.6]) cube([6, beam_w + 4, -lip_z0 + lip_t + 0.6]);
    translate([x0, yb - beam_w, lip_z0 - lip_t - 0.6]) cube([L, beam_w, lip_t + 0.6]);
    // tooth with lead-in chamfer
    translate([inner_x/2, 0, 0]) hull() {
        translate([-8, yb - 0.01, lip_z0 - lip_t]) cube([16, 0.01, lip_t]);
        translate([-8, yb, lip_z0 - 0.2]) cube([16, 1.8, 0.2]);
        translate([-8, yb, lip_z0 - lip_t]) cube([16, 0.6, 0.2]);
    }
    // pull tab
    translate([inner_x/2 - 5, -wall - 6, lip_z0 - lip_t - 0.6]) cube([10, yb - beam_w + wall + 6 + 0.01, 1.6]);
    translate([inner_x/2, -wall - 3.5, lip_z0 - lip_t - 1]) cylinder(d=3.5, h=3);
}

module lid() {
    difference() {
        union() {
            outer_shape(lid_t);
            // locating lip
            translate([0, 0, -lip]) difference() {
                translate([0.3, 0.3, 0]) cube([inner_x - 0.6, inner_y - 0.6, lip]);
                translate([0.3 + 1.6, 0.3 + 1.6, -1]) cube([inner_x - 3.8, inner_y - 3.8, lip + 2]);
                for (p = corner_cols()) translate(p) cylinder(r=col_r + 0.4, h=lip * 3, center=true);
            }
            // OLED posts
            for (sx = [-1, 1], sy = [-1, 1])
                translate([oled_c[0] + sx*oled_holes[0]/2, oled_c[1] + sy*oled_holes[1]/2, -(oled_gap + 2.5)])
                    cylinder(d=4.5, h=oled_gap + 2.5);
        }
        for (p = corner_cols()) {
            translate([p[0], p[1], -1]) cylinder(d=3.4, h=lid_t + 2);
            translate([p[0], p[1], lid_t - 1.8]) cylinder(d1=3.4, d2=6.6, h=1.81);
        }
        translate([oled_c[0] - oled_win[0]/2, oled_c[1] + oled_win_off - oled_win[1]/2, -5]) cube([oled_win[0], oled_win[1], 10]);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([oled_c[0] + sx*oled_holes[0]/2, oled_c[1] + sy*oled_holes[1]/2, -10]) cylinder(d=1.8, h=10 + lid_t - 0.6);
        // labels
        translate([bxp(carriers_x[0]), inner_y - 10, lid_t - 0.6]) linear_extrude(1) text("12V", size=5, halign="center");
        translate([bxp(carriers_x[1]), inner_y - 10, lid_t - 0.6]) linear_extrude(1) text("5V", size=5, halign="center");
        translate([inner_x/2, 6, lid_t - 0.6]) linear_extrude(1) text("SCOUT POWER", size=5, halign="center");
        // vents over the BEC / regulator corner
        for (i = [0:4]) translate([bxp(3) + i*3.5, by(66), -1]) cube([1.8, 14, lid_t + 2]);
    }
}

module board_ghost() {
    color("green", 0.6) translate([bx0, by0, standoff_h]) cube([bw, bh, bt]);
    // BluePill on its sockets, USB-C at the left edge
    color("royalblue", 0.8) translate([bx0, by(32 + 7.62 + 10.39), usb_z - 3.2]) cube([52.81, 20.78, 1.6]);
    color("silver") translate([bx0 - 0.5, usb_y - 4.5, usb_z - 1.6]) cube([7.5, 9, 3.2]);
    // high-current cables to the carrier lugs
    for (cx = carriers_x, s = [-1, 1]) color(s > 0 ? "red" : "black")
        translate([bxp(cx + s*5.72), by(-8.8), lug_z]) rotate([-90, 0, 0]) cylinder(d=7.5, h=inner_y - by(-8.8) + 25);
    for (cx = carriers_x) color("teal", 0.7)
        translate([bxp(cx) - 10.16, by(14.94), standoff_h + bt + 2.5]) cube([20.32, 27.94, 1.6]);
}

if (part == "base") base();
else if (part == "lid") translate([0, 0, lid_t]) rotate([180, 0, 0]) translate([0, -inner_y, 0]) lid();
else if (part == "openbox") { base(); board_ghost(); }
else {
    base();
    %board_ghost();
    translate([0, 0, inner_z + 15]) lid();
}
