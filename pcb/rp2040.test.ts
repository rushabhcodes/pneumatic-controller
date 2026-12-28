import { expect, test } from "bun:test"
import { mcu } from "./rp2040"

test("bare RP2040 board GPIO nets match firmware pin constants", async () => {
  const header = await Bun.file(new URL("../firmware/PneumaticController/pins.h", import.meta.url)).text()
  const constants = Object.fromEntries(Array.from(header.matchAll(/constexpr int (\w+) = (\d+);/g),
    ([,name,gpio]) => [name, Number(gpio)]))
  const gpioNets = Object.fromEntries(Object.values(mcu.pins).flatMap(([label,net]) => {
    const gpio = label.match(/^GPIO(\d+)(?:_ADC\d)?$/)
    return gpio && net ? [[net, Number(gpio[1])]] : []
  }))
  expect(gpioNets).toEqual(constants)
})
