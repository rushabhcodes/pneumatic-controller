import { Fragment, type ReactNode } from "react"
import { models } from "./models"

type Pad = readonly [pin: number, x: number, y: number, w: number, h: number, drill?: number]
type Model = (typeof models)[keyof typeof models]
type Land = {
  pads: readonly Pad[]
  width: number
  height: number
  z: number
  bodyY?: number
  model?: Model
  locatingHoles?: readonly (readonly [x: number, y: number, diameter: number])[]
}
export type Part = {
  ref: string
  mpn: string
  value: string
  land: Land
  x: number
  y: number
  rotation?: number
  flipSchematicPins?: boolean
  allowOffBoard?: boolean
  pins: Record<number, [label: string, net?: string]>
  manual?: boolean
}

export function paired(width: number, height: number, z: number, pads: Pad[], model?: Model): Land {
  return { width, height, z, pads, model }
}
export const r0603 = paired(1.6, 0.8, 0.55, [[1,-0.78,0,0.75,0.9],[2,0.78,0,0.75,0.9]], models.r0603)
export const c0603 = paired(1.6, 0.8, 0.85, [[1,-0.76,0,0.8,0.95],[2,0.76,0,0.8,0.95]], models.c0603)
export const c1206 = paired(3.2, 1.6, 1.6, [[1,-1.45,0,1.35,1.8],[2,1.45,0,1.35,1.8]], models.c1206)
export const c1210 = paired(3.2, 2.5, 2.5, [[1,-1.46,0,1.4,2.55],[2,1.46,0,1.4,2.55]], models.c1210)
export const sod323 = paired(1.7, 1.25, 0.9, [[1,-1.15,0,0.65,0.68],[2,1.15,0,0.65,0.68]], models.sod323)
export const sma = paired(4.5, 2.6, 2.3, [[1,-2.12,0,1.7,1.7],[2,2.12,0,1.7,1.7]], models.sma)
export const smb = paired(4.65, 3.65, 2.3, [[1,-2.32,0,2.15,2.4],[2,2.32,0,2.15,2.4]], models.smb)
export const fuse = paired(6.1, 2.5, 2.6, [[1,-2.8,0,2.3,2.7],[2,2.8,0,2.3,2.7]], models.fuse)
export const testpoint = paired(1.15, 1.15, 0.05, [[1,0,0,1.15,1.15]])
export const passive0402 = paired(1, 0.5, 0.55, [[1,-0.46,0,0.53,0.58],[2,0.46,0,0.53,0.58]], models.smallPassive)

export function gullwing(count: number, pitch: number, span: number, length: number, width: number,
  bodyWidth: number, bodyHeight: number, height: number, model: Model, ep?: [number, number]): Land {
  const half = count / 2
  const pads: Pad[] = []
  for (let i = 0; i < half; i++) {
    const y = (half - 1) * pitch / 2 - i * pitch
    pads.push([i+1, -span/2, y, length, width], [count-i, span/2, y, length, width])
  }
  if (ep) pads.push([count+1,0,0,ep[0],ep[1]])
  return paired(bodyWidth, bodyHeight, height, pads, model)
}
export const sot23 = gullwing(6, 0.95, 2.4, 1.1, 0.6, 1.6, 2.9, 1.45, models.sot23)
export const dcu8 = gullwing(8, 0.5, 2.7, 0.8, 0.29, 2, 2.3, 0.9, models.dcu8)
export const tssop14 = gullwing(14, 0.65, 5.8, 1.5, 0.42, 4.4, 5, 1.2, models.tssop14)
export const hssop14 = gullwing(14, 0.65, 5.8, 1.5, 0.45, 4.4, 5, 1.2, models.hssop14, [2.6,2.59])
export const hssop16 = gullwing(16, 0.65, 5.8, 1.5, 0.45, 4.4, 5, 1.2, models.hssop16, [3.3,3.3])
export const watchdogLand = gullwing(8, 0.65, 2.8, 0.6, 0.31, 3, 3, 1, models.watchdog, [1.5,1.75])
// JST XH horizontal header, with the local +Y axis pointing toward cable entry.
export const terminal: Land = { ...paired(7.4, 11.5, 5.75, [[1,-1.25,0,1.7,1.7,1],
  [2,1.25,0,1.7,1.7,1]], models.terminal), bodyY:3.45 }

export function passive(ref: string, mpn: string, value: string, land: Land, x: number, y: number,
  a: string, b: string, rotation = 0): Part {
  return { ref, mpn, value, land, x, y, rotation, pins:{1:["1",a],2:["2",b]} }
}
export function resistor(ref: string, code: string, value: string, x: number, y: number,
  a: string, b: string, rotation = 0) {
  return passive(ref, `RC0603FR-07${code}L`, value, r0603, x, y, a, b, rotation)
}
export function cap(ref: string, x: number, y: number, a: string, b = "GND", rotation = 0) {
  return passive(ref, "GRM188R71H104KA93D", "100 nF", c0603, x, y, a, b, rotation)
}
export function diode(ref: string, mpn: string, value: string, land: Land, x: number, y: number,
  cathode: string, anode: string, rotation = 0): Part {
  return { ref, mpn, value, land, x, y, rotation, pins:{1:["K",cathode],2:["A",anode]} }
}
export function connector(ref: string, value: string, x: number, y: number, p1: string, p2: string,
  rotation = -90): Part {
  return { ...passive(ref, "S2B-XH-A(LF)(SN)", value, terminal, x, y, p1, p2, rotation), manual:true }
}
export function tp(ref: string, net: string, x: number, y: number): Part {
  return { ref, mpn:"", value:net, land:testpoint, x, y, pins:{1:["TP",net]} }
}

export function Footprint({ part }: { part: Part }) {
  const {land} = part
  const left = -land.width/2
  const top = (land.bodyY ?? 0) + land.height/2
  const bottom = (land.bodyY ?? 0) - land.height/2
  const first = land.pads[0]
  const insertionDirection = part.ref === "J5" ? "from_bottom" : part.ref.startsWith("J") ? "from_top" : undefined
  return <footprint insertionDirection={insertionDirection}>
    <courtyardrect pcbY={land.bodyY ?? 0}
      width={Math.max(land.width, ...land.pads.map(([,x,,w]) => 2*Math.abs(x)+w)) + 0.36}
      height={Math.max(land.height, ...land.pads.map(([, ,y,,h]) => 2*Math.abs(y)+h)) + 0.36}/>
    {land.pads.map(([pin, x, y, w, h, drill]) => <Fragment key={pin}>{drill
      ? <platedhole pcbX={x} pcbY={y} shape="circle" outerDiameter={w} holeDiameter={drill} portHints={[`pin${pin}`]} />
      : <smtpad pcbX={x} pcbY={y} shape="rect" width={w} height={h} portHints={[`pin${pin}`]} />}</Fragment>)}
    {land.locatingHoles?.map(([x,y,diameter]) => <Fragment key={`${x},${y}`}>
      <hole pcbX={x} pcbY={y} diameter={diameter}/>
    </Fragment>)}
    {part.ref === "U1" && <silkscreencircle pcbX={-3.85} pcbY={3.3} radius={0.15} strokeWidth={0.13}/>}
    {part.ref === "Y1" && <silkscreencircle pcbX={first[1]} pcbY={top+0.52} radius={0.15} strokeWidth={0.13}/>}
    {part.ref !== "U1" && part.ref !== "Y1" && !part.allowOffBoard && part.ref[0] !== "R" && part.ref[0] !== "C" && !part.ref.startsWith("TP") && <>
      <silkscreenline x1={left} y1={top+0.23} x2={-left} y2={top+0.23} strokeWidth={0.14}/>
      <silkscreenline x1={left} y1={bottom-0.23} x2={-left} y2={bottom-0.23} strokeWidth={0.14}/>
      <silkscreencircle pcbX={first[1]} pcbY={top+0.52} radius={0.15} strokeWidth={0.13}/>
    </>}
  </footprint>
}

export const powerNets = new Set(["VIN", "SUPPLY_IN", "VALVE_12V", "USB_5V", "LOGIC_3V3", "CORE_1V1", "ADC_3V3"])

function schematicPinArrangement(part: Part) {
  if (part.flipSchematicPins) return { leftSide:[2], rightSide:[1] }
  if (Object.keys(part.pins).length !== 2) return undefined
  const first = part.pins[1][1] ?? ""
  const second = part.pins[2][1] ?? ""
  if (powerNets.has(first) || second === "GND") return { topSide:[1], bottomSide:[2] }
  if (powerNets.has(second) || first === "GND") return { topSide:[2], bottomSide:[1] }
  return undefined
}

export function Component({ part, schX, schY, sheet }: {
  part: Part; schX: number; schY: number; sheet: string
}) {
  const footprint: ReactNode = <Footprint part={part}/>
  const pins = Object.entries(part.pins)
  const pinLabels = Object.fromEntries(pins.map(([pin,[label]]) => [pin,label]))
  const pinAttributes = Object.fromEntries(pins.flatMap(([, [label,net]]) =>
    !net ? [[label, {doNotConnect:true}]] : []))
  return <>
    <chip name={part.ref} manufacturerPartNumber={part.mpn || undefined} schX={schX} schY={schY} schPinArrangement={schematicPinArrangement(part)} schSheetName={sheet} schSectionName={`${sheet}Section`}
      pcbX={part.x} pcbY={part.y} pcbRotation={part.rotation ?? 0} pinLabels={pinLabels} pinAttributes={pinAttributes}
      allowOffBoard={part.allowOffBoard} schWidth={part.ref === "U1" ? 2.815 : undefined}
      footprint={footprint} cadModel={part.land.model ?? null}/>
    {Object.entries(part.pins).map(([pin,[, net]]) => net
      ? <Fragment key={pin}><trace from={`.${part.ref} > .pin${pin}`} to={`net.${net}`}/></Fragment>
      : null)}
  </>
}
