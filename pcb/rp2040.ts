import { models } from "./models"
import { gullwing, paired, passive, passive0402, r0603, tp, type Part } from "./parts"

const leadWidth = 0.875
const leadHeight = 0.2
const leadCenter = 3.4375
const qfnPads = Array.from({length:14}, (_, i) => {
  const offset = 2.6 - i * 0.4
  return [
    [i+1,-leadCenter,offset,leadWidth,leadHeight],
    [i+15,-offset,-leadCenter,leadHeight,leadWidth],
    [i+29,leadCenter,-offset,leadWidth,leadHeight],
    [i+43,offset,leadCenter,leadHeight,leadWidth],
  ] as const
}).flat()
const qfn56 = paired(7, 7, 0.9, [...qfnPads, [57,0,0,3.2,3.2]], models.rp2040)

export const mcu: Part = {
  ref:"U1", mpn:"RP2040", value:"RP2040", land:qfn56, x:-21, y:0.4, rotation:90,
  pins:{
    1:["IOVDD1","LOGIC_3V3"], 2:["GPIO0"], 3:["GPIO1"], 4:["GPIO2"],
    5:["GPIO3"], 6:["GPIO4"], 7:["GPIO5"], 8:["GPIO6"], 9:["GPIO7"],
    10:["IOVDD2","LOGIC_3V3"], 11:["GPIO8"], 12:["GPIO9"], 13:["GPIO10"], 14:["GPIO11"],
    15:["GPIO12","ARM_REQ"], 16:["GPIO13","AIR_REQ"], 17:["GPIO14","PILOT_REQ"],
    18:["GPIO15","WD_KICK"], 19:["TESTEN","GND"], 20:["XIN","XTAL_IN"],
    21:["XOUT","XTAL_DRIVE"], 22:["IOVDD3","LOGIC_3V3"], 23:["DVDD1","CORE_1V1"],
    24:["SWCLK","SWCLK"], 25:["SWDIO","SWDIO"], 26:["RUN","RP_RUN"],
    27:["GPIO16","USB_OK"], 28:["GPIO17","VALVE_OK"],
    29:["GPIO18","WD_OK"], 30:["GPIO19","PRESS_OK"], 31:["GPIO20","RUN_Q"],
    32:["GPIO21"], 33:["IOVDD4","LOGIC_3V3"], 34:["GPIO22"], 35:["GPIO23"],
    36:["GPIO24"], 37:["GPIO25"], 38:["GPIO26_ADC0","AIR_ADC"], 39:["GPIO27_ADC1","PILOT_ADC"],
    40:["GPIO28_ADC2"], 41:["GPIO29_ADC3"], 42:["IOVDD5","LOGIC_3V3"],
    43:["ADC_AVDD","ADC_3V3"], 44:["VREG_VIN","LOGIC_3V3"], 45:["VREG_VOUT","CORE_1V1"],
    46:["USB_DM","USB_DM"], 47:["USB_DP","USB_DP"], 48:["USB_VDD","LOGIC_3V3"],
    49:["IOVDD6","LOGIC_3V3"], 50:["DVDD2","CORE_1V1"],
    51:["QSPI_SD3","FLASH_D3"], 52:["QSPI_SCLK","FLASH_CLK"], 53:["QSPI_SD0","FLASH_D0"],
    54:["QSPI_SD2","FLASH_D2"], 55:["QSPI_SD1","FLASH_D1"], 56:["QSPI_SS","FLASH_CS"],
    57:["GND","GND"],
  },
}

const soic8 = gullwing(8, 1.27, 7.06, 2.25, 0.63, 5.3, 5.3, 2.1, models.flash)
const crystal = paired(3.2, 2.5, 0.8, [
  [1,-1.1,-0.85,1.4,1.2],[2,1.1,-0.85,1.4,1.2],
  [3,1.1,0.85,1.4,1.2],[4,-1.1,0.85,1.4,1.2],
], models.crystal)
const button = paired(6, 3.5, 2.5, [
  [1,-3.875,0,1.25,1],[2,3.875,0,1.25,1],
], models.pts636)

function ceramic(ref: string, spec: "100 nF" | "1 µF" | "15 pF", x: number, y: number,
  net: string, rotation = 0) {
  const [mpn, model] = ({
    "100 nF":["GRM155R71C104KA88D", models.murata100nF],
    "1 µF":["GRM155R61A105KE15D", models.murata1uF],
    "15 pF":["GRM1555C1H150JA01D", models.murata15pF],
  } as const)[spec]
  return passive(ref, mpn, spec, { ...passive0402, model }, x, y, net, "GND", rotation)
}

export const mcuSupport: Part[] = [
  {ref:"U14", mpn:"W25Q16JVSSIQ", value:"2 MB QSPI flash", land:soic8,
    x:-24.4,y:-8.15,
    pins:{1:["CS","FLASH_CS"],2:["DO_IO1","FLASH_D1"],3:["WP_IO2","FLASH_D2"],4:["GND","GND"],
      5:["DI_IO0","FLASH_D0"],6:["CLK","FLASH_CLK"],7:["HOLD_IO3","FLASH_D3"],8:["VCC","LOGIC_3V3"]}},
  {ref:"Y1", mpn:"ABM8-272-T3", value:"12 MHz, 10 pF crystal", land:crystal,x:-14.65,y:-0.5,
    pins:{1:["XIN","XTAL_IN"],2:["CASE2","GND"],3:["XOUT","XTAL_OUT"],4:["CASE4","GND"]}},
  passive("R33","RC0402FR-071KL","1 kΩ crystal drive",{...passive0402,model:models.yageo1k0402},-14.8,2.25,"XTAL_DRIVE","XTAL_OUT"),
  ceramic("C31","100 nF",-18.7,-6.7,"LOGIC_3V3",90),
  ceramic("C15","15 pF",-14.9,-3.3,"XTAL_IN",90),
  ceramic("C16","15 pF",-13.1,2.35,"XTAL_OUT",90),
  ceramic("C17","1 µF",-25.9,4.05,"LOGIC_3V3",90),
  ceramic("C18","1 µF",-25.9,6.05,"CORE_1V1",90),
  ceramic("C19","100 nF",-16.30,4.45,"CORE_1V1",90),
  ceramic("C20","100 nF",-24.0,-4.72,"CORE_1V1"),
  ceramic("C21","100 nF",-19.2,-4.8,"LOGIC_3V3"),
  ceramic("C22","100 nF",-17.1,-4.9,"LOGIC_3V3"),
  ceramic("C23","100 nF",-16.35,-3.42,"LOGIC_3V3",90),
  ceramic("C24","100 nF",-19.9,5.55,"LOGIC_3V3"),
  ceramic("C25","100 nF",-22.65,5.3,"LOGIC_3V3"),
  ceramic("C26","100 nF",-26.0,-2.5,"LOGIC_3V3",90),
  ceramic("C27","100 nF",-26.1,-0.6,"LOGIC_3V3",90),
  ceramic("C28","100 nF",-23.0,6.8,"ADC_3V3"),
  passive("R34","RC0603FR-0710RL","10 Ω ADC filter",r0603,-20.5,7.4,"LOGIC_3V3","ADC_3V3"),
  passive("R35","RC0603FR-0710KL","10 kΩ flash CS pull-up",r0603,-30.1,-11.6,"LOGIC_3V3","FLASH_CS",90),
  passive("R36","RC0603FR-071KL","1 kΩ BOOTSEL",r0603,-27.1,-14.0,"FLASH_CS","BOOT_SEL"),
  passive("R37","RC0603FR-0710KL","10 kΩ reset pull-up",r0603,-14.7,10.2,"LOGIC_3V3","RP_RUN",90),
  passive("SW1","PTS636 SK25 SMTR LFS","BOOTSEL",button,-24.5,18.4,"BOOT_SEL","GND"),
  passive("SW2","PTS636 SK25 SMTR LFS","RESET",button,-14.6,18.4,"RP_RUN","GND"),
  tp("TP12","SWCLK",-24.5,22.2), tp("TP13","SWDIO",-21.96,22.2),
  tp("TP14","GND",-19.42,22.2), tp("TP15","LOGIC_3V3",-16.88,22.2),
]
