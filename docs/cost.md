# P0.1 cost planning

P0.1 budget in USD on 2026-12-27. P0.2 replaces the module with an RP2040 and support parts. A revised cost estimate is pending. This worksheet uses per-part budgeting assumptions, not vendor PCB or assembly quotes. Order quantity one can incur a panel minimum. Confirm live MPN pricing, source availability, attrition, substitutions and assembly setup with a supplier before release. Parts are listed individually with editable quantities and distributor lookup links. [Per-MPN cost CSV](board-cost-estimate.csv) · [Exact board BOM](../dist/bom.csv) · [PCB/assembly price reference](https://jlcpcb.com/pcb-assembly)

| Per assembled controller | 1 unit | 100 units, per unit |
| --- | ---: | ---: |
| Components, including XIAO and board headers | $37.74 | $22.35 |
| Four-layer bare PCB allocation | $12.00 | $2.20 |
| SMT setup, stencil, feeder allowance and placement | $35.00 | $5.00 |
| XIAO and header hand installation allowance | $5.00 | $2.25 |
| **Estimated assembled controller** | **$89.74** | **$31.80** |

| External hardware | Planning cost or status |
| --- | --- |
| Paasche A-AUAR-0 head | $185.00 public listing observed 2026-12-27. [Paasche](https://paascheairbrush.com/products/a-auar-0) |
| Paasche 27SC cup | $16.25 public listing observed 2026-12-27. [Paasche](https://paascheairbrush.com/products/27sc) |
| AirTAC PILOT valve | Order code and quote pending. Planning allowance $25–45. [AirTAC](https://us-en.airtac.com/upload/3V1-Series-Solenoid-Valve-202212151003216756.PDF) |
| AIR valve | Exact order code and quote pending. Planning allowance $25–55. |
| Pressure switch, separate regulators and manual block/vent | Pending selection. Planning allowance $70–120. |
| 12 V/3 A external regulated supply | Model and quote pending. Planning allowance $20–35. |
| Mounting plate, dry-side cover, M3 standoffs and pilot bracket | Fit and quote pending. Planning allowance $15–40. |
| USB-C data cable, coil leads and crimps | Planning allowance $15–25. Include four XHP-2 housings, 22 AWG crimp contacts, labeled harnesses and strain relief. |
| Tubing, fittings, shield and reservoir adapter | Dimensions and quote pending. Planning allowance $20–45. |

Estimates exclude shipping, import duties, commissioning, compressor, fit iteration and electrical certification. Confirm copper tolerance, stackup, minimum line/space and placement review before soliciting firm unit pricing.
