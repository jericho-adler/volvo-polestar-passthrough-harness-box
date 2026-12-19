# Volvo/Polestar Passthrough Harness Box — FlexRay

# 🧪 PRODUCED, IN TESTING 🧪

> [!WARNING]
> **This branch (`flexray-integration`) is being tested in a vehicle and firmware/signals mapped.**
> Assembled boards have been produced by JLCPCB. Treat the design as unproven until testing is finished.
> The `main` branch holds the last stable design.

A small automotive ADAS harness pass-through box designed in KiCad, built for **Volvo/Polestar** vehicles.
It sits inline on the camera/VCU harness and provides a fail-safe electrical bypass plus signal switching,
protected against automotive power-rail transients and ESD. This branch adds a man-in-the-middle tap on the
vehicle's FlexRay bus.

![Assembled board render, showing the VCU and CAR Harness connectors, the XIAO RP2350 and the three relays](3D%20models/Polestar_Flexray.png)

| Stepped lid | Flat lid |
|---|---|
| ![Bumper-case enclosure with the stepped lid, VCU label and chevrons pointing to the VCU connector end](3D%20models/enclosure/PolestarBox_render.png) | ![Bumper-case enclosure with the flat lid and the centred VCU badge with an arrow pointing to the VCU connector end](3D%20models/enclosure/PolestarBox_Flat_render.png) |

## Board

- **Board:** 98.0 × 58.0 mm, 4-layer (F.Cu / In1.Cu=GND / In2.Cu / B.Cu), 80 components, 126 nets.
  Corners are radiused 3.8 mm, concentric with the four M3 mounting holes
- **Power inputs:** VBAT and VOBD, each TVS-protected (SMAJ16A) and OR'd through Schottky diodes (STPS2H100ZFY) into a combined VIN rail
- **Fail-safe passthrough:** a DPDT relay (Omron G5V-2-H1 DC12) wired so the normally-closed contacts connect CAMERA↔VCU when the box is unpowered, and open when VIN is applied. The coil sits directly across VIN/GND, so the high-sensitivity `-H1` variant is used: 150 mW instead of 500 mW, and a 180% max coil voltage (21.6 V) that tolerates a running alternator rail
- **Signal switching:** two DG419 SPDT analog switches route CAMERA/VCU signal pairs under control of an `SBU 1` logic input
- **Protection:** PESD1CAN ESD diodes on signal lines at the connectors
- **Connectors:** JAE MX34032NF4 (32-pin automotive, ×2) for the harness pass-through, plus a USB-C and Molex connector

## FlexRay MITM

The FlexRay pair (harness pins 29 & 30) no longer runs straight from `J4` (car harness) to `J3` (VCU module).
It is cut into two independent halves — `FR_VEH_P`/`FR_VEH_N` on `J4` and `FR_ECU_P`/`FR_ECU_N` on `J3` —
each terminated in its own transceiver, with the microcontroller between them relaying frames. The bus can be
observed and rewritten in transit rather than merely bridged.

- **Controller:** Seeed **XIAO RP2350** module (`U4`), running [dynm/pico-flexray](https://github.com/dynm/pico-flexray)
- **Transceivers:** two **NXP TJA1082** (`U5` VCU module side on `J3`, `U6` car harness side on `J4`), one per bus half. Logic pins run
  to the XIAO as `FR1_*`/`FR2_*` (RXD/TXD/TXEN) with shared `FR_BGE` and `FR_STBN`; `VCC` on +5 V, `VIO` on
  +3.3 V so the module's own LDO sets the logic level
- **Fail-safe bypass:** a second DPDT relay `K2` (Omron G5V-2-H1 DC12) whose **normally-closed** contacts bridge
  the two halves back together. De-energized — unpowered box, crashed firmware, or the XIAO simply not driving
  it — the vehicle and ECU are wired directly to each other and the bus behaves as if the box were not there.
  Energizing it **splits** the bus into the MITM path. Driven from the XIAO via `FR_BYPASS_CTRL` → `Q2`
  (DMN3200U) with a 1N4148 flyback diode
- **Power:** `U3` **LM53601-Q1** buck (12 V → 5 V, always-on, forced PWM) with a 4.7 µH Coilcraft XAL4030
  inductor, feeding the XIAO's 5 V input; the XIAO's 3V3 regulator in turn supplies transceiver `VIO`
- **Protection:** PESD1FLEX ESD diodes (`D10`, `D11`) on each bus half at its connector

The original harness board — relay `K1` plus the two DG419 analog switches — is
**unchanged** and operates independently of the FlexRay circuit.

## Status

| | |
|---|---|
| Design | Complete — 80 components, 0 ERC errors, 0 DRC errors |
| Fabrication | **Produced** — assembled boards from JLCPCB |
| Firmware | In progress |
| Testing | **In progress** — in the vehicle, mapping firmware and signals |

## Files

| | |
|---|---|
| [`PCB Files/`](PCB%20Files/) | KiCad project: `Polestar_Flexray.kicad_{pro,sch,pcb}` |
| [`3D models/`](3D%20models/) | Board STEP and render, and the bumper-case enclosure in `enclosure/`: `PolestarBox_Bottom.3mf` with a stepped or flat top (`PolestarBox_Top_Stepped.3mf`, `PolestarBox_Top_Flat.3mf`), multicolour parts for an AMS (body, bumpers, text), and renders of both versions (`PolestarBox_render.png` stepped, `PolestarBox_Flat_render.png` flat) |

The schematic and board carry their own copies of every symbol and footprint, so the project opens on a
fresh clone without any extra libraries. Some 3D models point at a personal model directory and will show
as bare pads in KiCad's 3D viewer; the design itself is unaffected.

## Support

If you'd like to support the project and are planning to order a comma device, using my referral link would be appreciated: [refer.comma.ai/LJ2W8GG](https://refer.comma.ai/LJ2W8GG)

## License

Licensed under the [CERN Open Hardware Licence Version 2 - Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0).

## Disclaimer

This is a community hardware design shared as-is, with no warranty. It is designed specifically for Volvo/Polestar vehicles — using it on other platforms is unverified. **Use at your own risk.**
