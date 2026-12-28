import { Fragment } from "react"
import { Component, powerNets } from "./pcb/parts"
import { power } from "./pcb/power"
import { usbMcu } from "./pcb/usb-mcu"
import { interlock } from "./pcb/interlock"
import { drivers } from "./pcb/drivers"

export const parts = [...usbMcu, ...power, ...interlock, ...drivers]
export const boardSize = { width:68, height:52 }
export const mountHoles = [[-30,-22.25],[-30,22.25],[30,-22.25],[30,22.25]] as const

const nets = [...new Set(parts.flatMap(({pins}) => Object.values(pins).flatMap(([,net]) => net ? [net] : [])))]
const schematicSheets = [
  { name:"UsbMcu", title:"USB and RP2040", parts:usbMcu, columns:4 },
  { name:"Power", title:"Valve supply and supervision", parts:power, columns:6 },
  { name:"Interlock", title:"Pressure sensing and hardware interlock", parts:interlock, columns:6 },
  { name:"Drivers", title:"AIR and PILOT drivers", parts:drivers, columns:5 },
]

export default function PneumaticController() {
  return <board name="PneumaticController" title="Pneumatic controller • P0.1" {...boardSize}
    thickness={1.6} layers={4} material="fr4" minTraceWidth={0.2} minTraceToPadEdgeClearance={0.15}
    minViaPadDiameter={0.65} minViaHoleDiameter={0.3}
    minBoardEdgeClearance={0.35} isViaInPadAllowed={false} routeRemaining autorouter={{local:true}}>
    {nets.map(name => <Fragment key={name}><net name={name}
      isPowerNet={powerNets.has(name)}
      isGroundNet={name === "GND"}
      nominalTraceWidth={["VIN","SUPPLY_IN","VALVE_12V","AIR_OUT","PILOT_OUT"].includes(name) ? 0.36 : undefined}/>
    </Fragment>)}
    {schematicSheets.map(({name,title,parts:row,columns}, sheetIndex) => <Fragment key={name}>
      <schematicsheet name={name} displayName={title} sheetIndex={sheetIndex} sheetSize="ANSI_B" />
      <schematicsection name={`${name}Section`} displayName={title} />
      {row.map((part, i) => <Component key={part.ref} part={part} sheet={name}
        schX={(i%columns)*6} schY={-Math.floor(i/columns)*5} />)}
    </Fragment>)}
    {mountHoles.map(([x,y]) => <Fragment key={`${x},${y}`}><hole pcbX={x} pcbY={y} diameter={3.2} /></Fragment>)}
    <silkscreentext text="PNEUMATIC CTRL P0.1" pcbX={-17} pcbY={20} fontSize={1.35}/>
    <silkscreentext text="USB-C" pcbX={-29} pcbY={13} fontSize={1.05}/>
    <silkscreentext text="AIR  + / -" pcbX={29} pcbY={10.6} fontSize={1.0}/>
    <silkscreentext text="PILOT  + / -" pcbX={28.2} pcbY={-5.0} fontSize={0.84}/>
    <silkscreentext text="12V" pcbX={25.5} pcbY={-22.9} fontSize={0.84}/>
    <silkscreentext text="PRESS NO" pcbX={-0.6} pcbY={20.8} fontSize={0.84}/>
  </board>
}
