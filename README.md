# Pneumatic Controller P0.1

Editable tsCircuit design for the downward water-test spray station. The 68 × 52 mm, four-layer controller uses a XIAO RP2040 USB-C module, an external regulated 12 V valve supply, two current-sensing high-side stages and a hardware pressure, arm and watchdog interlock. The project is a prototype. Keep it out of procurement until the open items in the design review are closed.

## Build and inspect

Install [Bun 1.3.14](https://bun.sh/) and use the checked-in lockfile. The desktop CAM export uses KiCad 9.0.2 and its `pcbnew` Python module. Set `KICAD_PYTHON` if that module is installed under another Python.

```sh
bun install --frozen-lockfile
bun run typecheck
bun run test
bun run build
bun run export
bun run tsci build index.circuit.tsx --pcb-png --schematic-png
bun run tsci check netlist
bun run tsci check schematic-placement dist/pneumatic-controller.circuit.json
bun run tsci check placement dist/pneumatic-controller.circuit.json
bun run tsci check shorts dist/pneumatic-controller.circuit.json
bun run tsci check pcb-style dist/pneumatic-controller.circuit.json
```

The build command renders PCB, schematic and circuit JSON. Local autorouting can take several minutes. The export command also produces independent KiCad DRC, CAM/drill exports, a BOM, placement data and the 3D clearance model. It fails on unmatched source nets, traces, via annuli or drill hits, PCB DRC errors and unconnected items. The dev command starts the tsCircuit viewer from the editable entry point.

| Location | Contents |
| --- | --- |
| [index.circuit.tsx](index.circuit.tsx) and [pcb/](pcb/) | Board, placement and modular USB/MCU, 12 V protection, interlock and driver source |
| [Firmware](firmware/README.md) | Native USB CDC protocol, RP2040 build and first-flash commands |
| [Design review](docs/design.md) | Pneumatic decisions, electrical budget, pinout, hardware truth table and release blockers |
| [Bench plan](docs/bench.md) | Staged acceptance procedures and pending measurements |
| [Cost estimate](docs/cost.md) | Budget assumptions and per-MPN cost inputs |
| [dist/](dist/) | Generated artifacts for this revision, including firmware UF2 and CAM verification |

The CAM directory is for prototype review. The native tsCircuit schematic has four sheets for [USB and RP2040](dist/schematic-1.svg), [power](dist/schematic-2.svg), [interlocks](dist/schematic-3.svg) and [valve drivers](dist/schematic-4.svg).

Open the **3D** tab in the [published tsCircuit project](https://tscircuit.com/rushabhcodes/pneumatic-controller) to see the assembled board. The viewer uses [3D assets from `tsci import`](pcb/models.ts), including representative package models for parts that share a footprint. The XIAO RP2040 and watchdog use local visual models based on their package dimensions. The [clearance GLB](dist/assembly-envelope.glb) and printable [1:1 fit template](dist/fit-template.svg) are for early bracket, access and standoff checks. Verify mechanical fit with the actual parts.
