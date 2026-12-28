import { mkdir, writeFile } from "node:fs/promises"
import { isAbsolute, relative } from "node:path"
import { Circuit } from "tscircuit"
import { convertCircuitJsonToPcbSvg, convertCircuitJsonToSchematicSvg } from "circuit-to-svg"
import PneumaticController from "../index.circuit"

const circuit = new Circuit()
circuit.add(<PneumaticController />)
if (process.argv.includes("--unrouted")) circuit.pcbRoutingDisabled = true
await circuit.renderUntilSettled()
const json = circuit.getCircuitJson()
for (const item of json) {
  if (item.type === "cad_component" && item.model_glb_url && isAbsolute(item.model_glb_url)) {
    item.model_glb_url = relative("dist", item.model_glb_url)
  }
}
const sheets = json.filter(item => item.type === "schematic_sheet")
await mkdir("dist", {recursive:true})
await Promise.all([
  writeFile("dist/pneumatic-controller.circuit.json", JSON.stringify(json, null, 2) + "\n"),
  writeFile("dist/pcb.svg", convertCircuitJsonToPcbSvg(json)),
  ...sheets.map((sheet, index) =>
    writeFile(`dist/schematic-${(sheet.sheet_index ?? index) + 1}.svg`,
      convertCircuitJsonToSchematicSvg(json, { schematicSheetId:sheet.schematic_sheet_id }))),
])
const counts = Map.groupBy(json.filter(item => item.type.includes("error") || item.type.includes("warning")), item => item.type)
for (const [type, records] of counts) console.log(type, records.length, records.slice(0,2))
console.log(`${json.filter(x => x.type === "pcb_trace").length} PCB traces, ${json.filter(x => x.type === "pcb_via").length} vias`)

await import("./schematic")
