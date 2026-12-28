import { type Part, resistor as r, cap, sot23, tp } from "./parts"
import { mcu, mcuSupport } from "./rp2040"
import { usbPort } from "./usb-port"

export const usbSupervisors: Part[] = [
  {ref:"U5",mpn:"TPS3808G33DBVR",value:"3.3 V brownout",land:sot23,x:-13.4,y:-12.8,
    pins:{1:["RESET","USB_OK"],2:["GND","GND"],3:["MR","LOGIC_3V3"],4:["CT"],
      5:["SENSE","LOGIC_3V3"],6:["VDD","LOGIC_3V3"]} },
  {ref:"U6",mpn:"TPS3808G01DBVR",value:"USB VBUS supervisor",land:sot23,x:-19.0,y:-12.8,
    pins:{1:["RESET","USB_OK"],2:["GND","GND"],3:["MR","LOGIC_3V3"],4:["CT"],
      5:["SENSE","USB_SENSE"],6:["VDD","LOGIC_3V3"]} },
  r("R13","93K1","93.1 kΩ",-19.8,-16.1,"USB_5V","USB_SENSE"),
  r("R14","10K","10 kΩ",-16.1,-16.2,"USB_SENSE","GND"),
  r("R15","10K","10 kΩ",-11.3,-9.5,"USB_OK","LOGIC_3V3",90),
  cap("C6",-10.5,-14.9,"LOGIC_3V3","GND",90),
  cap("C7",-15.9,-9.8,"LOGIC_3V3","GND",90),
  tp("TP3","LOGIC_3V3",-22.3,-13.1),
  tp("TP4","USB_OK",-25.2,-12.25),
]

export const usbMcu = [mcu, ...usbPort, ...mcuSupport, ...usbSupervisors]
