# Pneumatic Controller P0.2

Editable tsCircuit design for the downward water-test spray station. The 68 × 52 mm, four-layer controller uses a board-mounted RP2040 with a USB-C receptacle and 2 MB QSPI flash, an external regulated 12 V valve supply, two current-sensing high-side stages and a hardware pressure, arm and watchdog interlock. The project is a prototype. Keep it out of procurement until the open items in the design review are closed.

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

The build command renders the PCB, schematic and circuit JSON. tsCircuit replays the saved four-layer copper. The export command also produces independent KiCad DRC, CAM/drill exports, a BOM, placement data and the 3D clearance model. It fails on unmatched source nets, traces, via annuli or drill hits, PCB DRC errors and unconnected items. The dev command starts the tsCircuit viewer from the editable entry point.

| Location | Contents |
| --- | --- |
| [index.circuit.tsx](index.circuit.tsx) and [pcb/](pcb/) | Board, placement and modular USB/MCU, 12 V protection, interlock and driver source |
| [Firmware](firmware/README.md) | Native USB CDC protocol, RP2040 build and first-flash commands |
| [Design review](docs/design.md) | Pneumatic decisions, electrical budget, pinout, hardware truth table and release blockers |
| [Station assembly](docs/assembly.md) | Framed spray bay, clear-lid RP2040 controller and dry-side pneumatics in 3D |
| [Bench plan](docs/bench.md) | Staged acceptance procedures and pending measurements |
| [Cost estimate](docs/cost.md) | P0.1 baseline and station hardware allowances |
| [dist/](dist/) | Generated artifacts for this revision, including firmware UF2 and CAM verification |

The CAM directory is for prototype review. The native tsCircuit schematic has sheets for [USB and logic power](dist/schematic-1.svg), [RP2040 pinout](dist/schematic-2.svg), [RP2040 support](dist/schematic-3.svg), [valve power](dist/schematic-4.svg), [interlocks](dist/schematic-5.svg) and [valve drivers](dist/schematic-6.svg).

The board uses [CAD from tsci import](pcb/models.ts) and KiCad’s matching C&K PTS636 switch model for BOOT and RESET. The USB-C receptacle and watchdog have PCB footprints while matching 3D assets are pending. The station shows the populated board through a clear Hammond lid, along with the shield, catch tray and two supplier-modeled Clippard regulators. Approximate valve, spray head and cup models show how the wiring, air hoses and water feed run through the station. The GitHub integration builds both views in tsCircuit Cloud. [Published board](https://tscircuit.com/rushabhcodes/pneumatic-controller?preview_file=dist%2Findex%2Fcircuit.json#3d) · [Station 3D view](https://tscircuit.com/rushabhcodes/pneumatic-controller?preview_file=dist%2Fassembly%2Fstation%2Fcircuit.json#3d)
