import { mkdir, writeFile } from "node:fs/promises"
import { usbMcu } from "../pcb/usb-mcu"
import { power } from "../pcb/power"
import { interlock } from "../pcb/interlock"
import { drivers } from "../pcb/drivers"
import type { Part } from "../pcb/parts"

const blocks = [
  { title:"USB data and RP2040", parts:usbMcu },
  { title:"12 V input and rail supervision", parts:power },
  { title:"Pressure and hardware interlock", parts:interlock },
  { title:"Valve outputs and current sense", parts:drivers },
]
const escape = (str:string) => str.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;")
const text = (x:number,y:number,value:string,cls="",anchor="start") =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" class="${cls}">${escape(value)}</text>`
const path = (d:string) => `<path d="${d}"/>`
const W = 250
const gap = 20

function renderPart(p:Part, x:number, y:number) {
  const entries = Object.entries(p.pins)
  const n = entries.length
  const height = 62 + Math.max(1,n) * 17
  const body = [
    `<rect class="card" width="${W}" height="${height}" rx="5"/>`,
    text(12,21,`${p.ref}   ${p.value}`,"ref"),
  ]
  if (p.mpn) body.push(text(12,40,p.mpn,"mpn"))
  else body.push(text(12,40,"Exposed test pad","mpn"))
  for (const [index,[pin,[label,net]]] of entries.entries()) {
    const y = 60 + index * 17
    body.push(text(12,y,`${pin}  ${label}`,"pin"))
    if (net) {
      body.push(path(`M108,${y-4} H129`))
      body.push(`<circle cx="130" cy="${y-4}" r="2.3"/>`)
      body.push(text(138,y,net,"net"))
    } else {
      body.push(path(`M110,${y-7} l6,6 m0,-6 l-6,6`))
      body.push(text(138,y,"Open","nc"))
    }
  }
  return {height, markup:`<g transform="translate(${x},${y})">${body.join("")}</g>`}
}

const columns = 6
const width = 2*gap + columns*W + (columns-1)*gap
let y = 92
const markup = [
  text(gap,38,"Pneumatic Controller P0.2","title"),
  text(gap,66,"Connections use named nets. Matching net names are electrically common. Open terminals are intentionally unwired.","legend"),
]
for (const block of blocks) {
  markup.push(`<rect x="${gap}" y="${y}" width="${width-2*gap}" height="34" rx="5" class="bar"/>`)
  markup.push(text(gap+12,y+23,block.title,"section"))
  y += 44
  // Place tall devices first so the passive rows use the remaining vertical space.
  const heights = new Array<number>(columns).fill(y)
  const sorted = [...block.parts].sort((a,b)=>Object.keys(b.pins).length-Object.keys(a.pins).length)
  for (const p of sorted) {
    const col = heights.indexOf(Math.min(...heights))
    const card = renderPart(p,gap+col*(W+gap),heights[col])
    markup.push(card.markup)
    heights[col] += card.height+gap
  }
  y = Math.max(...heights)
}
await mkdir("dist",{recursive:true})
await writeFile("dist/schematic.svg",`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${y}" viewBox="0 0 ${width} ${y}">
<style>
text{font-family:DejaVu Sans,sans-serif;fill:#192b38;font-size:11px}
.title{font-size:27px;font-weight:700}.legend{font-size:14px}.section{font-size:16px;fill:white;font-weight:700}
.bar{fill:#23495b}.card{fill:white;stroke:#c7d4db;stroke-width:1}
.ref{font-size:12px;font-weight:700}.mpn,.nc{fill:#576a74}.net{font-weight:700;fill:#186054}
path,circle{fill:none;stroke:#186054;stroke-width:1.1}
</style><rect width="${width}" height="${y}" fill="#f4f8fa"/>${markup.join("\n")}</svg>\n`)
