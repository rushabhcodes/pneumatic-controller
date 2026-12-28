import { models } from "./models"
import { paired, passive, passive0402, c0603, r0603, sod323, sot23, type Part } from "./parts"

// GCT USB4110-GF-A. Each common contact pair uses one shared solder land.
// The four wide lands are shortened 0.09 mm at the locating-hole end.
const usb = {
  ...paired(8.94, 8, 3.4, [
    [1,-3.2,3.725,0.6,1.06],[2,-2.4,3.725,0.6,1.06],[3,-0.75,3.68,0.3,1.15],
    [4,-1.25,3.68,0.3,1.15],[5,-0.25,3.68,0.3,1.15],[6,0.25,3.68,0.3,1.15],
    [7,0.75,3.68,0.3,1.15],[8,1.25,3.68,0.3,1.15],[9,1.75,3.68,0.3,1.15],
    [10,-1.75,3.68,0.3,1.15],[11,2.4,3.725,0.6,1.06],[12,3.2,3.725,0.6,1.06],
    [13,-5.11,3.105,2.18,2],[14,-5.11,-0.825,2.18,2],
    [15,5.11,3.105,2.18,2],[16,5.11,-0.825,2.18,2],
  ]),
  locatingHoles:[[-2.89,2.605,0.65],[2.89,2.605,0.65]] as const,
}
// SOT-25 uses the same three-pad side as SOT-23-6, with no center pad opposite.
const ldoLand = paired(1.6, 2.9, 1.45, [
  [1,-1.30,0.95,1.10,0.62],[2,-1.30,0,1.10,0.62],[3,-1.30,-0.95,1.10,0.62],
  [4,1.30,-0.95,1.10,0.62],[5,1.30,0.95,1.10,0.62],
], models.ldo)
const usbSeriesResistor = { ...passive0402, model: models.yageo27r0402 }

export const usbConnector: Part = {
  ref:"J5", mpn:"USB4110-GF-A", value:"USB-C data and logic power", land:usb,
  x:-31.7,y:1.5,rotation:-90,allowOffBoard:true,
  pins:{1:["A1_B12","GND"],2:["A4_B9","USB_5V"],3:["B7","USB_DN_CONN"],4:["CC1","USB_CC1"],
    5:["A6","USB_DP_CONN"],6:["A7","USB_DN_CONN"],7:["B6","USB_DP_CONN"],8:["SBU1"],
    9:["CC2","USB_CC2"],10:["SBU2"],11:["A9_B4","USB_5V"],12:["A12_B1","GND"],
    13:["SHIELD1","GND"],14:["SHIELD2","GND"],15:["SHIELD3","GND"],16:["SHIELD4","GND"]},
}

export const usbPort: Part[] = [
  usbConnector,
  {ref:"U15",mpn:"AP2112K-3.3TRG1",value:"USB 3.3 V regulator",land:ldoLand,
    x:-28.25,y:14.1,rotation:90,
    pins:{1:["VIN","USB_5V"],2:["GND","GND"],3:["EN","USB_5V"],4:["NC"],5:["VOUT","LOGIC_3V3"]}},
  {ref:"D8",mpn:"USBLC6-2SC6",value:"USB data ESD protection",land:{...sot23,model:models.usbDataEsd},x:-27.7,y:10.0,rotation:90,
    pins:{1:["IO1A","USB_DP_CONN"],2:["GND","GND"],3:["IO2A","USB_DN_CONN"],
      4:["IO2B","USB_DN_CONN"],5:["VBUS","USB_5V"],6:["IO1B","USB_DP_CONN"]}},
  {ref:"D9",mpn:"PESD5V0S1BA,115",value:"USB VBUS ESD protection",land:{...sod323,model:models.usbPowerEsd},x:-30.7,y:10.15,rotation:90,
    pins:{1:["K","USB_5V"],2:["A","GND"]}},
  passive("R38","RC0603FR-075K1L","5.1 kΩ CC1 Rd",r0603,-24.4,10.3,"USB_CC1","GND",90),
  passive("R39","RC0603FR-075K1L","5.1 kΩ CC2 Rd",r0603,-30.8,-6.45,"USB_CC2","GND"),
  passive("R40","RC0402FR-0727RL","27 Ω USB DM",usbSeriesResistor,-26.21,2.03,"USB_DN_CONN","USB_DM"),
  passive("R41","RC0402FR-0727RL","27 Ω USB DP",usbSeriesResistor,-26.21,0.95,"USB_DP_CONN","USB_DP"),
  passive("C29","GRM188R61E105KA12D","1 µF USB input",c0603,-31.0,14.0,"USB_5V","GND",90),
  passive("C30","GRM188R61A225KE34D","2.2 µF 3.3 V output",c0603,-25.55,13.7,"LOGIC_3V3","GND",90),
]
