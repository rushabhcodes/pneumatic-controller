import { type Part, connector, resistor as r, cap, diode, tp, sma, hssop14 } from "./parts"

function highSide(ref: string, channel: "AIR" | "PILOT", x: number, y: number): Part {
  return {ref,mpn:"TPS1H100BQPWPRQ1",value:`${channel} 100 mΩ high-side`,land:hssop14,x,y,rotation:90,
    pins:{1:["NC1"],2:["GND","GND"],3:["IN",`${channel}_EN`],4:["NC4"],
      5:["OUT1",`${channel}_OUT`],6:["OUT2",`${channel}_OUT`],7:["OUT3",`${channel}_OUT`],
      8:["VS1","VALVE_12V"],9:["VS2","VALVE_12V"],10:["VS3","VALVE_12V"],11:["NC11"],
      12:["DIAG_EN",`${channel}_EN`],13:["CL",`${channel}_ILIM`],14:["CS",`${channel}_CS`],
      15:["PAD","GND"]} }
}

export const drivers: Part[] = [
  connector("J2","AIR",24.5,15.5,"AIR_OUT","GND"),
  connector("J3","PILOT",24.5,0.0,"PILOT_OUT","GND"),
  highSide("U12","AIR",19.0,15.0),
  highSide("U13","PILOT",19.0,1.9),
  r("R25","2K4","2.4 kΩ",15.5,10.3,"AIR_ILIM","GND"),
  r("R26","2K4","2.4 kΩ",16.3,-2.8,"PILOT_ILIM","GND"),
  r("R27","47K","47 kΩ",11.5,17.2,"AIR_EN","GND",90),
  r("R28","47K","47 kΩ",15.1,4.5,"PILOT_EN","GND",90),
  // 1.5 kohm total sets CS gain. The midpoint sees 2.94 V at a 4.9 V diagnostic.
  r("R29","604R","604 Ω",14.9,13.2,"AIR_CS","AIR_ADC",90),
  r("R30","909R","909 Ω",12.9,13.2,"AIR_ADC","GND",90),
  r("R31","604R","604 Ω",14.9,0.7,"PILOT_CS","PILOT_ADC",90),
  r("R32","909R","909 Ω",12.9,0.7,"PILOT_ADC","GND",90),
  cap("C13",22.1,10.1,"VALVE_12V","GND",180),
  cap("C14",20.4,-3.35,"VALVE_12V","GND",90),
  diode("D6","B340A-13-F","AIR flyback Schottky",sma,18.8,21.5,"AIR_OUT","GND"),
  diode("D7","B340A-13-F","PILOT flyback Schottky",sma,25.3,6.3,"PILOT_OUT","GND"),
  tp("TP8","AIR_ADC",10.4,13.2),
  tp("TP9","PILOT_ADC",11.0,3.8),
  tp("TP10","AIR_EN",8.0,9.2),
  tp("TP11","PILOT_EN",7.3,3.4),
]
