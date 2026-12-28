import { assembly } from "tscircuit"
import PneumaticController from "../index.circuit"
import stationFrame from "./mechanical/station-frame.glb"
import pressureRegulator from "./vendor/clippard-mar-1-6.glb"
import enclosureBase from "./vendor/hammond-1554fgy-base.glb"
import clearEnclosureLid from "./vendor/hammond-1554f2gycl-lid.glb"

const meterYUpModel = {
  modelBoardNormalDirection: "y+" as const,
  modelUnitToMmScale: 1000,
  modelOriginPosition: { x: 0, y: 0, z: 0 },
}

// Blender's rear rail at Y = 109 mm is Z = -0.109 m in the exported glTF.
const regulatorRailPcbY = -109

export default function StationAssembly() {
  return <assembly.device name="pneumatic_station">
    <PneumaticController />
    <assembly.subassembly
      name="station_frame"
      displayName="Station frame, catch tray and clear splash divider"
      cadModel={{ ...meterYUpModel, glbUrl: stationFrame }}
    />
    <assembly.subassembly
      name="controller_enclosure_base"
      displayName="Hammond 1554F polycarbonate enclosure base"
      purchaseUrls={["https://www.hammfg.com/part/1554F2GYCL"]}
      cadModel={{ ...meterYUpModel, glbUrl: enclosureBase }}
    />
    <assembly.subassembly
      name="controller_enclosure_lid"
      displayName="Hammond 1554F2GYCL clear lid"
      cadModel={{ ...meterYUpModel, glbUrl: clearEnclosureLid }}
    />
    <assembly.subassembly
      name="air_pressure_regulator"
      displayName="AIR branch · Clippard MAR-1-6 pressure regulator"
      purchaseUrls={["https://www.clippard.com/part/MAR-1-6"]}
      cadModel={{
        ...meterYUpModel,
        glbUrl: pressureRegulator,
        positionOffset: { x: -35, y: regulatorRailPcbY, z: 49 },
      }}
    />
    <assembly.subassembly
      name="pilot_pressure_regulator"
      displayName="PILOT branch · Clippard MAR-1-6 pressure regulator"
      purchaseUrls={["https://www.clippard.com/part/MAR-1-6"]}
      cadModel={{
        ...meterYUpModel,
        glbUrl: pressureRegulator,
        positionOffset: { x: 44, y: regulatorRailPcbY, z: 49 },
      }}
    />
  </assembly.device>
}
