# Station assembly

The station model places the populated P0.2 controller in a removable dry-side tray. The overspray shield separates the electronics and valves from the downward-facing spray head, vented reservoir and drip tray. The water-test card sits at the nominal 50 mm nozzle standoff.

| In the model | Shows |
| --- | --- |
| Blue tubing | AIR regulator → 2/2 normally closed valve → downstream pressure switch tee → head atomizing port |
| Orange tubing | PILOT regulator → AirTAC 3/2 valve → head activation port |
| Dark pneumatic tubing | Shared supply isolation and the PILOT exhaust toward the outside of the enclosure |
| Electrical harness | USB-C to host, J1 to the external 12 V supply, J2 to AIR, J3 to PILOT and J4 to the pressure switch |
| Mounts and guards | M3 PCB standoffs, pilot adapter, cover and connector access, shield, support frame and test card |

Open the native tsCircuit project at [assembly/station.circuit.tsx](../assembly/station.circuit.tsx). Its **Remove controller lid** explosion stage lifts the cover while the board and harness stay in place. Collision checking for the reference meshes is incomplete.

```bash
bun run tsci dev assembly/station.circuit.tsx
bun run tsci build assembly/station.circuit.tsx --glbs
blender -b --python-exit-code 1 --python scripts/render-station.py -- dist/assembly/station/3d.glb dist/station-overview.png
```

Edit [the Blender model script](../scripts/model-station.py) to adjust the station geometry and regenerate the individual meshes. The project uses the same PCB source for the board view and the station assembly.

```bash
blender -b --python-exit-code 1 --python scripts/model-station.py
```

The PCB uses its routed geometry and exposes the bare RP2040, flash and crystal when the lid is lifted. The pilot valve envelope uses the flying-lead family drawing, including the 23 × 32 mm footprint, 63.5 mm height and 15 mm mounting pitch. The head, cup, AIR valve candidate, regulators, pressure switch, power supply and enclosure are visual reference models. Confirm the exact hardware, port locations, fitting lengths, hose bends and clearances before using this layout for fabrication. [Design review](design.md) · [AirTAC 3V1 family drawing](https://us-en.airtac.com/upload/3V1-Series-Solenoid-Valve-202212151003216756.PDF) · [Paasche A-AUAR-0](https://paascheairbrush.com/products/a-auar-0) · [Paasche 27SC](https://paascheairbrush.com/products/27sc)
