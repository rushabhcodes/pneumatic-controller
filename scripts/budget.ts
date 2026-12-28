const supply = { nominal:12, tolerance:0.03, ampRating:3, roundTripCableOhms:0.15 }
const maxVolts = supply.nominal * (1+supply.tolerance)
const minimumOhmsAt20C = (watts:number) => supply.nominal ** 2 / watts
// Proxy for a copper winding at 0 C, with a resistance tolerance to be confirmed.
const windingFactor = 0.90 * (1 + 0.00393 * (0-20))
const worstCurrent = (watts:number) => maxVolts / (minimumOhmsAt20C(watts) * windingFactor)
const limitMin = 1.233 * 2000 / (2400*1.01) * 0.8
const valveBudgetA = 0.65
const idleEstimateA = 0.005
const efuseGuaranteedA = 2.0
const valvePathWorstOhms = 0.23 // provisional allowance for fuse plus hot eFuse
const driverHotOhms = 0.166
const coilVoltage = supply.nominal * (1-supply.tolerance) -
  (2*valveBudgetA+idleEstimateA)*(supply.roundTripCableOhms+valvePathWorstOhms) -
  valveBudgetA*driverHotOhms
console.log(JSON.stringify({
  supply, idle12VA:idleEstimateA, limitingColdResistanceOhms:maxVolts/valveBudgetA,
  perChannelDesignCapA:valveBudgetA, estimatedMinimumDriverLimitA:limitMin,
  conservativeEfuseLimitA:efuseGuaranteedA,
  driverLimitMargin:limitMin/valveBudgetA-1,
  efuseLimitMargin:efuseGuaranteedA/(valveBudgetA*2+idleEstimateA)-1,
  loadedCoilTerminalVProvisional:coilVoltage,
  efuse12VInputRampMs:8e3*12*10e-9*1e3,
  efuseOutputCapCurrentA:22e-6*12/(8e3*12*10e-9),
  nominalLoadCases:[
    {coils:"AIR 2.5 W only",nominalA:2.5/12,coldHighLineA:worstCurrent(2.5)},
    {coils:"AIR 2.5 W + PILOT 2.5 W",nominalA:5/12,coldHighLineA:2*worstCurrent(2.5)},
    {coils:"AIR 6.5 W + PILOT 2.5 W",nominalA:9/12,coldHighLineA:worstCurrent(6.5)+worstCurrent(2.5)},
    {coils:"AIR 7.0 W only",nominalA:7/12,coldHighLineA:worstCurrent(7)},
    {coils:"AIR 6.5 W + PILOT 6.5 W",nominalA:13/12,coldHighLineA:2*worstCurrent(6.5)},
  ],
  railMonitorNominalV:{
    rawUvRelease:0.4*(1+267/10), valveRailUvRelease:0.4*(1+267/10),
    uvDropoutTypical:0.3945*(1+267/10),
    rawOverVoltageTrip:0.4*(1+324/10), efuseUvRelease:1.19*(1+82.5/10),
    efuseOvervoltageTrip:1.19*(1+105/10), module5VThreshold:0.405*(1+93.1/10),
  },
  capacitorStoredEnergyJAtHighLine:0.5*22e-6*maxVolts**2,
  coilEnergyJForExample100mH:0.5*0.1*valveBudgetA**2,
},null,2))
