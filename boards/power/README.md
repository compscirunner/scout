# Scout power monitor board

A DIN-rail board that measures the battery/12 V rail and the 5 V rail: voltage, current and power. It reports over CAN to the Pico and shows readings on a 0.96″ OLED in the lid.

| | |
|---|---|
| MCU | WeAct BluePill Plus (STM32F103C8), in sockets |
| Current | Pololu 5477 (±50 A, 12 V/BAT) and 5476 (±25 A, 5 V) ACS37100 carriers |
| Voltage | STM32 ADC1+ADC2 in dual simultaneous mode: each rail's V and I are sampled at the same instant |
| CAN | WCMCU-230 (SN65HVD230) module, PB8 = RX / PB9 = TX (remapped), 2× screw terminals + TERM jumper |
| Power | battery → P6KE18A TVS → 1N5819 → 0.5 A PTC → Matek Micro BEC (5 V) → BluePill |
| PCB | 85 × 80 mm, 2-layer, **all through-hole**: order bare boards from JLC and hand-solder |

See `PARTS.md` for datasheets, dimensions, the pin plan and why each part was chosen.

## Layout

```
gen/design.py        single source of truth: parts, positions, nets
gen/footprints.py    custom footprints -> kicad/scout_power.pretty
gen/build_pcb.py     placement + nets + GND pours + keep-outs -> kicad/scout_power.kicad_pcb
gen/build_sch.py     schematic (net labels on every pin) -> kicad/scout_power.kicad_sch
gen/route.py         Freerouting autoroute, zone fill, DRC report (kicad/drc.rpt)
gen/fab.sh           Gerbers + drill -> fab/scout_power_jlc.zip, BOM -> fab/BOM.csv
enclosure/           OpenSCAD DIN-rail case (base + lid STLs)
```

To regenerate everything:

```
python3 gen/footprints.py && python3 gen/build_pcb.py && python3 gen/build_sch.py \
  && python3 gen/route.py && ./gen/fab.sh
```

This needs KiCad 7 (`pcbnew` Python module) and the Freerouting CLI at `~/.local/share/freerouting/cli/freerouting-cli`. If you edit the board by hand in KiCad, don't rerun `build_pcb.py`, because it regenerates the board from `design.py` and would overwrite your edits.

## Ordering (JLC)

Upload `fab/scout_power_jlc.zip` with these settings: 2 layers, 1.6 mm, 1 oz, HASL. No assembly is needed. Rail current never flows through this PCB: it goes through the Pololu carriers' M4 lugs, which overhang the top edge.

## Assembly notes

- **BEC:** lies flat, **component side up**, on a 1×4 header through its castellations (OUT at the top, IN at the bottom, as marked on the silkscreen). Leave the 9 V solder pad OPEN.
- **Pololu carriers:** fit them chip side up with a 1×7 male header soldered through both boards. Support them with M2 **nylon** standoffs and screws, about 2.5 mm, matching the header's plastic spacer.
- **WCMCU-230:** lies flat on a 1×6 header, **label side up** (chip facing down). Its printed pin labels must line up with the board silkscreen (3V3 at the bottom). Remove the module's onboard 120 Ω resistor unless this node sits at an end of the CAN bus. Use the J5 jumper for termination instead.
- **OLED:** J6 (top, between the sensors) carries GND, 3V3, SCL and SDA. There are no pull-ups on the board; the OLED module has its own.

## Enclosure

- **Top wall:** 4 cable holes, 10 mm each, for 8 AWG cables, engraved `12V / BAT` and `5V RAIL`, each with `IN` and `OUT`. The cables run straight in at lug height and bolt to the carriers' M4 holes:
  - **12V / BAT:** IN = from battery (after the main fuse), OUT = to the 12 V loads.
  - **5V RAIL:** IN = from the 5 V DC-DC, OUT = to the 5 V loads.

  Current must flow IN → OUT (IP+ → IP−) for readings to be positive. Ground returns do **not** pass through the box.
- **Bottom wall:** slots for the screw terminals. J1 takes small-gauge wires (BAT+ and GND from the battery, plus a 5 V rail sense wire); J3/J4 are CAN.
- **Left wall:** USB-C cutout, centred on the BluePill's connector. `usb_z` assumes a female socket plus male header stack of 11 mm, so adjust `header_stack` if yours differs.
- **Lid:** OLED window and M2 posts, held by 4× M3 self-tapping screws into the corner columns.
- **DIN clip:** fixed hooks on the upper rail flange and a snap latch on the lower one (release it with a screwdriver in the pull tab).

The renders `enclosure/render_*.png` show the cable routing and the USB cutout.

Print in PETG. Check these against your parts before printing: the `oled_holes` spacing and `oled_win` size, and the latch fit (print a test piece).

## USB-C

The USB-C port powers the board and is used for flashing. The BluePill feeds VBUS into its 5V pin through a diode, so USB and the BEC can be connected at the same time. Note that the STM32F103 cannot run USB and CAN together: they share packet RAM. Use USB for the bootloader and debugging, and CAN in normal running.
