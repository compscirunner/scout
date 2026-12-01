# Scout power-monitor board: parts reference

Mechanical data comes from Pololu's drill guide `cs13a-drill.dxf` and its dimension drawing `acs37100-current-sensor-carriers-dimensions.pdf` (29 May 2026).

## Current sensors: Pololu ACS37100 compact carriers

| Rail | Pololu # | IC | Range | Sensitivity | Zero-current out |
|------|----------|----|-------|-------------|------------------|
| 12 V | 5477 | ACS37100LMATR-050B3 | ±50 A | 26.4 mV/A | 1.65 V |
| 5 V  | 5476 | ACS37100LMATR-025B3 | ±25 A | 52.8 mV/A | 1.65 V |

- Supply: 3.0–3.6 V (3.3 V typical), 10 mA each.
- Output is analog and **not ratiometric**: `Vout = 1.65 V + S × I`. It stays in the 0–3.3 V range, so it can go straight to a 3.3 V MCU ADC.
- FAULT is an overcurrent output with an internal 10 kΩ pull-up. Pololu notes that the datasheet's VOC table and FAULT pull-up figures are wrong.
- Bandwidth is DC–10 MHz, so put an RC filter in front of the ADC.
- Thermal: Pololu reached about 35 A continuous on the 50 A board, and recommends monitoring temperature above 25 A average.
- Links:
  - 5477: https://www.pololu.com/product/5477
  - 5476: https://www.pololu.com/product/5476
  - STEP model: https://www.pololu.com/file/0J2264/acs37100-current-sensor-compact-carriers.step

### Footprint (identical for both)

Board size is 27.94 × 20.32 mm (1.1″ × 0.8″) and 1.57 mm thick. The tallest part (the IC) sits 2.6 mm above the board.

Coordinates are in mm from the lower-left corner of the board, with X along the 27.94 mm edge and the logic header at the right-hand end.

| Feature | Qty | Drill Ø | Positions (x, y) |
|---------|-----|---------|------------------|
| IP+/IP− main current holes (M4 / 8 AWG) | 2 | 4.32 | (4.19, 4.45), (4.19, 15.88) |
| Secondary current holes (M2 / 14 AWG) | 2 | 2.18 | (9.27, 3.18), (9.27, 17.15) |
| Current terminal block, 5.08 mm pitch | 2 | 1.27 | (1.78, 7.62), (1.78, 12.70) |
| Current terminal block, 3.56 mm pitch | 2 | 1.27 | (3.81, 8.38), (3.81, 11.94) |
| Current 0.1″ header | 2 | 1.02 | (6.10, 8.89), (6.10, 11.43) |
| Misc 0.1″ | 2 | 1.02 | (12.06, 1.27), (12.06, 19.05) |
| **Mounting holes (M2)** | 4 | 2.18 | (15.24, 2.54), (22.86, 2.54), (15.24, 17.78), (22.86, 17.78) |
| **Logic header, 7 pins at 2.54 mm** | 7 | 1.02 | x = 26.42, y = 2.54 … 17.78 |

Logic header pin order, read from the isometric silkscreen: VREF, FLT, OUT, VDD, GND, VOC, GND. **Check which end is pin 1 against the STEP model or a real board before routing.**

The isolation gap between the current side and the logic side runs along x ≈ 19.05.

## MCU: WeAct BluePill Plus (STM32F103C8T6)

This board comes from the AliExpress order of 2026-05-04 (WeAct Studio Official Store, 1 pc). It was chosen because:

- It has hardware CAN (bxCAN).
- It has a 12-bit ADC with 10 channels, which is much more linear than the ESP32 ADCs. That matters for current sensing.
- The ST-Link V2 programmer is already in the inventory.

Other inventory boards with CAN were rejected:

- ESP32-S3 / C3 SuperMini: they have TWAI, but their ADCs are poor for this job.
- BlackPill F411: has no CAN.

Sources: https://github.com/WeActStudio/BluePill-Plus, HDK V1.1 schematic and board-shape PDF.

### Mechanical

- Board size is 52.81 × 20.78 mm.
- Two 1×20 headers at 2.54 mm pitch, with the rows **15.22 mm** apart (use 15.24 / 0.6″ on our PCB).
- SWD is a 4-pin right-angle header at the end away from the USB-C connector, in the order GND, SCK (PA14), DIO (PA13), 3V3.
- There are no mounting holes, so the board is held by its headers. Mount it with the USB-C end reachable for flashing, or flash it over SWD.

### Header pinout

The pin lists below are numbered from the USB-C end.

- Top row: 5V, G, 3V3, R(NRST), B11, B10, B1, B0, A7, A6, A5, A4, A3, A2, A1, A0, C15, C14, C13, VB
- Bottom row: B12, B13, B14, B15, A8, A9, A10, A11, A12, A15, B3, B4, B5, B6, B7, B8, B9, 5V, G, 3V3

### Power and onboard parts

- 5V (VCC) feeds an ME6209 3.3 V LDO. The rated input is 3.3–5.5 V, so the 5V pin must **not** be fed 12 V.
- PB2 drives the blue LED (active high).
- PA0 has the KEY button, with 330 Ω to 3.3 V when pressed, so don't use PA0 as an ADC input.
- PA4–PA7 go to an unpopulated SPI-flash footprint, so they are free.
- PA11/PA12 go to USB-C, with a **fixed 1.5 kΩ pull-up on PA12**. CAN is therefore remapped to **PB8 = CAN_RX and PB9 = CAN_TX**. The F103 can't run USB and CAN at the same time anyway.

### Pin plan (draft)

| Function | Pin |
|----------|-----|
| 12 V sensor OUT | PA1 (ADC1_IN1) |
| 12 V sensor VREF | PA2 (ADC1_IN2) |
| 5 V sensor OUT | PA3 (ADC1_IN3) |
| 5 V sensor VREF | PA4 (ADC1_IN4) |
| 12 V rail voltage divider | PA5 (ADC1_IN5) |
| 5 V rail voltage divider | PA6 (ADC1_IN6) |
| Battery / spare analog | PA7, PB0, PB1 |
| 12 V sensor FAULT | PB12 (EXTI) |
| 5 V sensor FAULT | PB13 (EXTI) |
| CAN RX / TX | PB8 / PB9 (remap) |
| Status LED | PB2 (onboard) |
| OLED I2C1 SCL / SDA | PB6 / PB7 (4-pin header: GND, 3V3, SCL, SDA; jumper wires to the lid display) |

## CAN transceiver

The inventory has an SN65HVD230 module (3.3 V, 5 pcs) and an MCP2551 module (5 V parts, not used).

- **Power-monitor board:** put an SN65HVD230 chip directly on the PCB, assembled by JLC, along with a 120 Ω termination resistor behind a jumper.
- **Pico side:** the Pico has no CAN controller. Use the can2040 PIO software CAN library with one of the SN65HVD230 modules, so no MCP2515 is needed.

## System decisions (2026-11-30)

- **Battery:** 12 V AGM now, a 12 V 100 Ah LiFePO4 (100 A BMS) later. Design for 9–15.5 V operation with a 22 V full-scale measurement range.
- **Rails:** the 12 V rail is the battery itself, behind its fuse or switch. A DC-DC converter makes the 5 V rail from it.
- **Board power:** comes from the battery side, so the monitor stays alive when the 5 V rail is off. The user has a **BEC** that may do this. Its model and size are still needed. **The output must be ≤ 5.5 V**, because the BluePill's LDO is rated for 5.5 V max.
- **Voltage sense:** BAT/12 V uses a 68 k / 12 k divider (22 V full scale). The 5 V rail uses 10 k / 10 k (6.6 V full scale).
- **ADC:** ADC1 and ADC2 run in dual regular-simultaneous mode with DMA. The current and voltage of each rail are sampled as a pair at the same instant.
- **RC filters:** each current input and its paired voltage input get identical RC filters so their timing stays matched.

## JLC parts found (jlcsearch.tscircuit.com, 2026-11-30)

| Part | LCSC | Type | Notes |
|------|------|------|-------|
| SN65HVD230DR | C12084 | preferred ext | CAN transceiver, SOIC-8 |
| L78M05ABDT-TR | C58069 | basic | 5 V LDO in DPAK, only needed if the BEC is not used |
| SMBJ18A | C726827 | ext | TVS on the battery input |

## Display

- A 0.96″ 128×64 I2C OLED (SSD1315/SSD1306, already in the AliExpress inventory) mounts in the enclosure lid.
- It connects with jumper wires to a 4-pin header on the PCB that carries GND, 3V3, SCL and SDA.
- The bus is I2C1 on PB6/PB7. PB8/PB9 stay free for CAN.
- The OLED module has its own I2C pull-ups, so the board has none. The R11/R12 footprints were removed to make room for the flat BEC.

## Build decisions (2026-11-30, later)

- **All through-hole, hand-soldered.** JLC makes the bare PCB only; parts come from AliExpress.
- **Board power:** the Matek Micro BEC (6–30 V in, 5 V out, 1.5 A) is mounted on the PCB through a 1×4 header in its castellations (OUT, GND, GND, IN). The L78M05 is dropped.
- **CAN:** the WCMCU-230 module (pins 3V3, GND, CTX, CRX, CANH, CANL) plugs into a 1×6 socket. The MCP2551 was rejected because it is a 5 V part and its VIH (3.5 V) exceeds the STM32's 3.3 V output.
- **Pololu header orientation:** confirmed from Pololu's top-view pinout photo (0J14124). With the chip side up and IP+ at the top, the pins run VREF, FAULT, VOUT, VDD, GND, VOC, GND from top to bottom, which matches the drill DXF.
- **Pins:** I2C1 on PB6/PB7 for the OLED; UART1 on PA9/PA10 broken out on J8; spare analog PA7/PB0/PB1 on J7.
