import { mkdir, writeFile } from "node:fs/promises"
import { parts, boardSize, mountHoles } from "../index.circuit"

const fields = (values: Array<string | number>) =>
  values.map(value => `"${String(value).replaceAll('"', '""')}"`).join(",")
const groups = Map.groupBy(parts.filter(p => p.mpn), p => p.mpn)
const bom = [
  "References,Quantity,MPN,Value,Assembly,Supplier lookup",
  ...Array.from(groups, ([mpn, group]) => fields([
    group.map(p => p.ref).join(" "), group.length, mpn, group[0].value,
    group[0].manual ? "Manual" : "SMT",
    `https://www.digikey.com/en/products/result?keywords=${encodeURIComponent(mpn)}`,
  ])),
]
const placement = [
  "Ref,Val,Package,PosX,PosY,Rot,Side",
  ...parts.filter(p => p.mpn && !p.manual).map(p =>
    fields([p.ref, p.mpn, `${p.land.width}x${p.land.height}`, p.x, p.y, p.rotation ?? 0, "top"])),
]
const manual = [
  "Ref,MPN,X-mm,Y-mm,Counterclockwise degrees",
  ...parts.filter(p => p.manual).map(p => fields([p.ref,p.mpn,p.x,p.y,p.rotation ?? 0])),
]
await mkdir("build", {recursive:true})
await mkdir("dist", {recursive:true})
await Promise.all([
  writeFile("dist/bom.csv", bom.join("\n") + "\n"),
  writeFile("dist/placement.csv", placement.join("\n") + "\n"),
  writeFile("dist/manual-assembly.csv", manual.join("\n") + "\n"),
  writeFile("build/parts.json", JSON.stringify({ parts, boardSize, mountHoles })),
])
