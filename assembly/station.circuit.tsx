import { assembly } from "tscircuit"
import PneumaticController from "../index.circuit"
import enclosureBase from "./vendor/hammond-1554fgy-base.glb"
import enclosureLid from "./vendor/hammond-1554fgy-lid.glb"

const enclosureModelFrame = {
  modelBoardNormalDirection: "y+" as const,
  modelUnitToMmScale: 1000,
  modelOriginPosition: { x: 0, y: 0, z: 0 },
}

export default function StationAssembly() {
  return <assembly.device name="pneumatic_station">
    <PneumaticController />
    <assembly.subassembly
      name="controller_enclosure_base"
      displayName="Hammond 1554FGY enclosure base"
      cadModel={{ ...enclosureModelFrame, glbUrl: enclosureBase }}
    />
    <assembly.subassembly
      name="controller_enclosure_lid"
      displayName="Hammond 1554FGY lid, removed for service"
      cadModel={{
        ...enclosureModelFrame,
        glbUrl: enclosureLid,
        positionOffset: { x: 0, y: 96, z: -34 },
      }}
    />
  </assembly.device>
}
