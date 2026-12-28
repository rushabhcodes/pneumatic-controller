# Station assembly

The 390 × 255 mm base carries an open aluminum frame with a spray bay on the left and service access on the right. The spray bay has a catch tray, a test-card location and mounts for the downward-facing head and upright fluid cup. A clear acrylic divider separates the spray bay from the controller and divider-side valve carrier. The spray head and test card sit closer to the divider. The dimensions and mounting plates are provisional while the fittings, cable bends and final hardware are checked. [Editable frame geometry](../scripts/model-station-frame.py)

The populated 68 × 52 mm RP2040 board sits on the dry side in a Hammond 1554F2GYCL case with its clear lid installed. Hammond specifies a 119 × 89 × 61 mm external size. The base and lid geometry come from Hammond's STEP assembly. The 3D view uses a translucent lid and groups the 12 V and two coil cables through a removable right-side plate and a shared retaining clip. USB remains accessible on the left, with the pressure-switch pair exiting near the divider. The factory bosses need an adapter for the PCB's 60 × 44.5 mm hole pitch. Check the PCB adapter, glands, connectors and lid access against a physical sample. [Hammond enclosure and CAD](https://www.hammfg.com/part/1554F2GYCL) · [PCB fit template](../dist/fit-template.svg)

Both Clippard MAR-1-6 regulator candidates are on the dry-side rear rail using the manufacturer's STEP model. Their 10–60 psig range and #10-32 ports require a fit check with the selected adapters, valves and head. The BOOT and RESET switches use the matching C&K PTS636 model from KiCad. [Clippard regulator and CAD](https://www.clippard.com/part/MAR-1-6) · [Switch STEP](https://gitlab.com/kicad/libraries/kicad-packages3D/-/blob/master/Button_Switch_SMD.3dshapes/SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS.step) · [KiCad model license](../pcb/vendor/KiCad-LICENSE.md)

The station uses the following nominal envelopes for the hardware whose CAD or exact selection is pending. Dimensions omit mounting tolerances and some external fittings.

| Part | Layout assumption |
| --- | --- |
| AirTAC 2V02508FIT AIR valve | 50 × 28 × 43 mm, including coil |
| AirTAC 3V106FIT PILOT valve | 30 × 23 × 42 mm, including coil |
| Paasche A-AUAR-0 spray head | Ø31 mm body, 79 mm to the nozzle tip |
| Paasche 27SC gravity cup | Ø43 × 64 mm with cap and outlet |
| Normally open pressure switch | 28 × 20 × 24 mm |
| External 12 V DC supply | 76 × 27 × 24 mm |

| Route color | Modeled connections |
| --- | --- |
| Gray air hose | Off-station shop air → isolation/filter assembly → tee → both regulator inlets. The PILOT exhaust runs separately to an open muffler on the dry side, outside the controller case. |
| Orange air hose | AIR regulator → AIR valve → downstream sensing tee → head atomizing port. The tee also feeds the nearby pressure switch. |
| Blue air hose | PILOT regulator → valve port P. Valve port A → head activation port. |
| Pale aqua hose | Vented 27SC cup → spray head fluid inlet. |
| Red and black wire pairs | J1 12 V supply and return. J2 AIR coil and return. J3 PILOT coil and return. |
| Violet wire pair | J4 normally open pressure switch contact. |
| Dark jacket | J5 USB to off-station host. The supply input cord terminates at the off-station AC boundary. |

The two valve outlets face the divider. Their downstream lines pass directly through to the head, with the sensing tee and pressure switch beside the atomizing inlet.

| Downstream hose centerline | v0.2.7 | Revised layout | Reduction |
| --- | ---: | ---: | ---: |
| AIR valve to atomizing inlet, via sensing tee | 244 mm | 85 mm | 65% |
| PILOT valve to actuator | 272 mm | 120 mm | 56% |

These lengths come from the rounded CAD centerlines and omit fitting bores. Flowing pressure and spray timing will be measured at the bench. The AIR valve's 7 W coil exceeds the 0.65 A channel budget under the existing worst-case assumptions. [Bench acceptance](bench.md) · [AIR valve and regulator screening](design.md)

The case and divider geometry include indicative feedthroughs. Hose outside diameters are 6 mm for AIR and the cup line, 4 mm for PILOT and the pressure tap, and 6–7 mm for incoming air. The fixture and cable routing are for layout review. Confirm actual port positions, hose bend radii, gland sizes, chassis bonding and clearance before drilling or cutting cables. [Editable station connections](../scripts/model-station-connections.py) · [Electrical connector pinout](design.md) · [Paasche spray head](https://paascheairbrush.com/products/a-auar-0) · [Paasche cup](https://paascheairbrush.com/products/27sc)

Open the **3D** tab on tsCircuit with **assembly/station/circuit.json** selected to orbit the frame. Select **index/circuit.json** for the bare board assembly. The GitHub integration builds both views and exports the GLBs in tsCircuit Cloud. [Station 3D view](https://tscircuit.com/rushabhcodes/pneumatic-controller?preview_file=dist%2Fassembly%2Fstation%2Fcircuit.json#3d)
