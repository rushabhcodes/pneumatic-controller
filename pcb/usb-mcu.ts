import { type Part, xiaoLand, resistor as r, cap, sot23, tp } from "./parts"

export const usbMcu: Part[] = [
  {ref:"U1",mpn:"102010428",value:"XIAO RP2040 USB-C",land:xiaoLand,x:-24.0,y:1.5,rotation:90,manual:true,
    pins:{1:["D0","AIR_ADC"],2:["D1","PILOT_ADC"],3:["D2","PRESS_OK"],4:["D3","VALVE_OK"],
      5:["D4","ARM_REQ"],6:["D5","AIR_REQ"],7:["D6","PILOT_REQ"],8:["D7","WD_KICK"],
      9:["D8","WD_OK"],10:["D9","RUN_Q"],11:["D10","USB_OK"],12:["3V3","LOGIC_3V3"],
      13:["GND","GND"],14:["5V","USB_5V"]} },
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
  tp("TP4","USB_OK",-25.2,-13.1),
]
