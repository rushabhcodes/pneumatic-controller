import { fanoutTracePath } from "@tscircuit/props"
import savedRoutes from "./pcb/rp2040-routes.json"
import { Fragment } from "react"
import { Component, powerNets } from "./pcb/parts"
import { power } from "./pcb/power"
import { usbMcu, usbSupervisors } from "./pcb/usb-mcu"
import { mcu, mcuSupport } from "./pcb/rp2040"
import { usbPort } from "./pcb/usb-port"
import { interlock } from "./pcb/interlock"
import { drivers } from "./pcb/drivers"

export const parts = [...usbMcu, ...power, ...interlock, ...drivers]
export const boardSize = { width:68, height:52 }
export const mountHoles = [[-30,-22.25],[-30,22.25],[30,-22.25],[30,22.25]] as const

const pcbTracePaths = savedRoutes.map((route) => fanoutTracePath.parse(route))

const nets = [...new Set(parts.flatMap(({pins}) => Object.values(pins).flatMap(([,net]) => net ? [net] : [])))]
const schematicSheets = [
  { name:"Usb", title:"USB-C and logic power", parts:[...usbPort, ...usbSupervisors], columns:4, pitch:10 },
  { name:"Mcu", title:"RP2040 pinout", parts:[mcu], columns:1, pitch:6 },
  { name:"McuSupport", title:"RP2040 clock, flash, debug and decoupling", parts:mcuSupport, columns:6, pitch:8 },
  { name:"Power", title:"Valve supply and supervision", parts:power, columns:6, pitch:6 },
  { name:"Interlock", title:"Pressure sensing and hardware interlock", parts:interlock, columns:6, pitch:6 },
  { name:"Drivers", title:"AIR and PILOT drivers", parts:drivers, columns:5, pitch:6 },
]

export default function PneumaticController() {
  return <board name="PneumaticController" title="Pneumatic controller • P0.2" {...boardSize}
    thickness={1.6} layers={4} material="fr4" minTraceWidth={0.18} minTraceToPadEdgeClearance={0.12}
    minViaPadDiameter={0.50} pcbStyle={{viaPadDiameter:0.50, viaHoleDiameter:0.25}} minViaHoleDiameter={0.25}
    minBoardEdgeClearance={0.35} isViaInPadAllowed={false} routeRemaining autorouter={{local:true}}>
    {/* Replay the copper exported from FreeRouting and checked in KiCad. */}
    <autoroutingphase phaseIndex={0} pcbTracePaths={pcbTracePaths} />
    {nets.map(name => <Fragment key={name}><net name={name}
      isPowerNet={powerNets.has(name)}
      isGroundNet={name === "GND"}
      nominalTraceWidth={["VIN","SUPPLY_IN","VALVE_12V","AIR_OUT","PILOT_OUT"].includes(name) ? 0.36 : undefined}/>
    </Fragment>)}
    {schematicSheets.map(({name,title,parts:row,columns,pitch}, sheetIndex) => <Fragment key={name}>
      <schematicsheet name={name} displayName={title} sheetIndex={sheetIndex} sheetSize="ANSI_B" />
      <schematicsection name={`${name}Section`} displayName={title} />
      {row.map((part, i) => <Component key={part.ref} part={part} sheet={name}
        schX={(i%columns)*pitch} schY={-Math.floor(i/columns)*5} />)}
    </Fragment>)}
    {mountHoles.map(([x,y]) => <Fragment key={`${x},${y}`}><hole pcbX={x} pcbY={y} diameter={3.2} /></Fragment>)}
    <silkscreentext text="PNEUMATIC CTRL P0.2" pcbX={-15} pcbY={24} fontSize={1.15}/>
    <silkscreentext text="USB-C" pcbX={-31.3} pcbY={-5.32} fontSize={0.85}/>
    <silkscreentext text="BOOT" pcbX={-24.5} pcbY={15.7} fontSize={0.95}/>
    <silkscreentext text="RESET" pcbX={-14.6} pcbY={15.7} fontSize={0.95}/>
    <silkscreentext text="AIR  + / -" pcbX={29} pcbY={10.6} fontSize={1.0}/>
    <silkscreentext text="PILOT  + / -" pcbX={28.2} pcbY={-5.0} fontSize={0.84}/>
    <silkscreentext text="12V" pcbX={25.5} pcbY={-22.9} fontSize={0.84}/>
    <silkscreentext text="PRESS NO" pcbX={-0.6} pcbY={20.8} fontSize={0.84}/>
  </board>
}
