# Controller enclosure and station

The tsCircuit assembly places the routed 68 × 52 mm RP2040 PCB inside the Hammond 1554FGY enclosure. The lid sits beside the base so the controller is visible in the default 3D view. Hammond specifies an external size of 119 × 89 × 61 mm. The base, lid, gasket and hardware come from the supplier's STEP assembly, converted to glTF for viewing. [Hammond 1554FGY and 3D CAD](https://www.hammfg.com/part/1554FGY)

The enclosure is a fit-study candidate. Its factory bosses require a mounting adapter for this PCB's 60 × 44.5 mm hole pitch. Confirm cable glands, connector clearance and service access before ordering or modifying the case. [Printable fit template](../dist/fit-template.svg)

The BOOT and RESET models use the C&K PTS636Sx25 footprint's matching KiCad STEP asset, converted to glTF. [KiCad STEP](https://gitlab.com/kicad/libraries/kicad-packages3D/-/blob/master/Button_Switch_SMD.3dshapes/SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS.step) · [License](../pcb/vendor/KiCad-LICENSE.md)

The station section shows the planned AIR and PILOT valves, regulators, pressure switch, spray head, cup, shield and tubing. Those parts need matching supplier CAD files before they can be included in the 3D assembly. [Station section](../dist/station-section.svg) · [Pneumatic design review](design.md)

Open the **3D** tab on tsCircuit and choose **assembly/station/circuit.json** in the build selector for the enclosure view. Choose **index/circuit.json** for the board by itself. The GitHub integration runs the build and exports both models. [Published tsCircuit package](https://tscircuit.com/rushabhcodes/pneumatic-controller?preview_file=dist%2Fassembly%2Fstation%2Fcircuit.json#3d)
