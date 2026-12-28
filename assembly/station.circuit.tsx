import { assembly } from "tscircuit"
import PneumaticController from "../index.circuit"
import airValve from "./models/air-valve.glb"
import controllerLid from "./models/controller-lid.glb"
import controllerTray from "./models/controller-tray.glb"
import frame from "./models/frame.glb"
import gravityCup from "./models/gravity-cup.glb"
import harness from "./models/harness.glb"
import pilotValve from "./models/pilot-valve.glb"
import pressureSwitch from "./models/pressure-switch.glb"
import regulators from "./models/regulators.glb"
import shield from "./models/shield.glb"
import sprayHead from "./models/spray-head.glb"
import tubing from "./models/tubing.glb"

const stationParts = [
  { name: "frame", displayName: "Frame, drip tray, and test card", url: frame },
  { name: "shield", displayName: "Overspray shield", url: shield },
  { name: "controller_tray", displayName: "Controller tray and M3 mounting hardware", url: controllerTray },
  { name: "controller_lid", displayName: "Controller lid", url: controllerLid },
  { name: "spray_head", displayName: "Paasche A-AUAR-0 spray head", url: sprayHead },
  { name: "gravity_cup", displayName: "Vented 27SC gravity cup", url: gravityCup },
  { name: "air_valve", displayName: "AIR 2/2 NC valve candidate", url: airValve },
  { name: "pilot_valve", displayName: "AirTAC 3V1-06 PILOT valve", url: pilotValve },
  { name: "regulators", displayName: "Separate AIR and PILOT regulators", url: regulators },
  { name: "pressure_switch", displayName: "Downstream pressure switch candidate", url: pressureSwitch },
  { name: "tubing", displayName: "Pneumatic tubing, isolation and exhaust", url: tubing },
  { name: "harness", displayName: "USB, power, coil and pressure wiring", url: harness },
]

export default function StationAssembly() {
  return <assembly.device name="pneumatic_station">
    <PneumaticController />
    {stationParts.map(({ name, displayName, url }) => (
      <assembly.subassembly key={name} name={name} displayName={displayName}
        cadModel={{
          glbUrl: url,
          modelBoardNormalDirection: "y+",
          modelUnitToMmScale: 1000,
          modelOriginPosition: { x: 0, y: 0, z: 0 },
        }} />
    ))}
    <assembly.explosion.stage name="remove_controller_lid">
      <assembly.explosion.move targetRef="controller_lid" offZ={37} />
    </assembly.explosion.stage>
  </assembly.device>
}
