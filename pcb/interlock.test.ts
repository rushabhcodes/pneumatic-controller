import { expect, test } from "bun:test"
import { interlock } from "./interlock"
import { drivers } from "./drivers"

test("schematic gates enforce AIR and closed pressure before PILOT", () => {
  const chips = Object.fromEntries([...interlock, ...drivers].map(part => [part.ref, part]))
  // Pin triples come from the TI quad-gate datasheets. Use the actual schematic nets.
  const gatePins = [[1,2,3],[4,5,6],[9,10,8],[12,13,11]]
  const gates = ["U9","U10","U11"].flatMap(ref => gatePins.flatMap(([a,b,out]) => {
    const chip = chips[ref]
    const output = chip.pins[out][1]
    return output ? [{a:chip.pins[a][1]!, b:chip.pins[b][1]!, output, nand:ref === "U10"}] : []
  }))
  const inputs = ["RUN_Q","ARM_REQ","AIR_REQ","PILOT_REQ","PRESS_OK","USB_OK","VALVE_OK","WD_OK"]
  function evaluate(mask: number) {
    const logic = new Map(inputs.map((key, i) => [key, Boolean(mask & (1<<i))]))
    for (let pass = 0; pass < gates.length; ++pass) {
      for (const {a,b,output,nand} of gates) {
        if (logic.has(a) && logic.has(b)) logic.set(output,nand !== (logic.get(a) && logic.get(b)));
      }
    }
    return logic
  }
  expect(chips.U8.pins[6][1]).toBe("CLEAR_N")
  expect(chips.U8.pins[1][1]).toBe("ARM_REQ")
  expect(chips.U12.pins[3][1]).toBe("AIR_EN")
  expect(chips.U13.pins[3][1]).toBe("PILOT_EN")
  for (let mask = 0; mask < 256; ++mask) {
    const g = evaluate(mask)
    const air = g.get("RUN_Q") && g.get("ARM_REQ") && g.get("AIR_REQ")
    const pilot = air && g.get("PRESS_OK") && g.get("PILOT_REQ");
    const clear = g.get("USB_OK") && g.get("VALVE_OK") && g.get("WD_OK") &&
      (!g.get("PILOT_REQ") || (air && g.get("PRESS_OK")))
    expect(g.get("AIR_EN")).toBe(air)
    expect(g.get("PILOT_EN")).toBe(pilot)
    expect(g.get("CLEAR_N")).toBe(clear)
    if (!clear) {
      const reset = evaluate(mask & ~1)
      expect(reset.get("AIR_EN")).toBe(false)
      expect(reset.get("PILOT_EN")).toBe(false)
    }
  }
})
