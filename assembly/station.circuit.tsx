import { assembly } from "tscircuit"
import PneumaticController from "../index.circuit"
import stationFrame from "./mechanical/station-frame.glb"
import enclosureBase from "./mechanical/controller-case-cable-openings.glb"
import stationHardware from "./mechanical/station-hardware.glb"
import routedServices from "./mechanical/station-routed-services.glb"
import pressureRegulator from "./vendor/clippard-mar-1-6.glb"
import clearEnclosureLid from "./vendor/hammond-1554f2gycl-lid.glb"

const meterYUpModel = {
  modelBoardNormalDirection: "y+" as const,
  modelUnitToMmScale: 1000,
  modelOriginPosition: { x: 0, y: 0, z: 0 },
}

// The regulator rail is Y = 117 mm in the fixture's Blender coordinates.
const regulatorRailPcbY = -117

export default function StationAssembly() {
  return <assembly.device name="pneumatic_station">
    <PneumaticController />
    <assembly.subassembly
      name="station_frame"
      displayName="Station frame, catch tray and clear splash divider"
      cadModel={{ ...meterYUpModel, glbUrl: stationFrame }}
    />
    <assembly.subassembly
      name="station_hardware"
      displayName="Provisional valves, spray head, cup, fittings, and service connectors"
      cadModel={{ ...meterYUpModel, glbUrl: stationHardware }}
    />
    <assembly.subassembly
      name="station_routed_services"
      displayName="Power, USB, valve and pressure wiring, air hoses, and water feed"
      cadModel={{ ...meterYUpModel, glbUrl: routedServices }}
    />
    <assembly.subassembly
      name="controller_enclosure_base"
      displayName="Hammond 1554F enclosure base with a right-side harness service opening"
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
        positionOffset: { x: 8, y: regulatorRailPcbY, z: 62 },
      }}
    />
    <assembly.subassembly
      name="pilot_pressure_regulator"
      displayName="PILOT branch · Clippard MAR-1-6 pressure regulator"
      purchaseUrls={["https://www.clippard.com/part/MAR-1-6"]}
      cadModel={{
        ...meterYUpModel,
        glbUrl: pressureRegulator,
        positionOffset: { x: 59, y: regulatorRailPcbY, z: 62 },
      }}
    />
  </assembly.device>
}
