import { assembly } from "tscircuit"
import PneumaticController from "../index.circuit"
import pressureRegulator from "./vendor/clippard-mar-1-6.glb"
import enclosureBase from "./vendor/hammond-1554fgy-base.glb"
import enclosureLid from "./vendor/hammond-1554fgy-lid.glb"

const vendorModelFrame = {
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
      cadModel={{ ...vendorModelFrame, glbUrl: enclosureBase }}
    />
    <assembly.subassembly
      name="controller_enclosure_lid"
      displayName="Hammond 1554FGY lid, removed for service"
      cadModel={{
        ...vendorModelFrame,
        glbUrl: enclosureLid,
        positionOffset: { x: 0, y: 96, z: -34 },
      }}
    />
    <assembly.subassembly
      name="air_pressure_regulator"
      displayName="AIR branch · Clippard MAR-1-6 pressure regulator"
      purchaseUrls={["https://www.clippard.com/part/MAR-1-6"]}
      cadModel={{
        ...vendorModelFrame,
        glbUrl: pressureRegulator,
        positionOffset: { x: 82, y: 15, z: -12 },
      }}
    />
    <assembly.subassembly
      name="pilot_pressure_regulator"
      displayName="PILOT branch · Clippard MAR-1-6 pressure regulator"
      purchaseUrls={["https://www.clippard.com/part/MAR-1-6"]}
      cadModel={{
        ...vendorModelFrame,
        glbUrl: pressureRegulator,
        positionOffset: { x: 82, y: -24, z: -12 },
      }}
    />
  </assembly.device>
}
