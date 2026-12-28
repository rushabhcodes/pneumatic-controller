import pts636Model from "./vendor/kicad-ck-pts636sx25.glb"

// CAD metadata from tsci import. Rotations align packages and cable exits with
// the land patterns in parts.tsx. The part numbers identify the model assets.
function importedModel(part: string, uuid: string, z = 0, rotationOffset = 0) {
  const asset = "https://modelcdn.tscircuit.com/easyeda_models/assets/"
  return {
    objUrl: `${asset}${part}.obj?uuid=${uuid}`,
    stepUrl: `${asset}${part}.step?uuid=${uuid}`,
    modelOriginPosition: { x: 0, y: 0, z },
    rotationOffset,
  }
}

export const models = {
  r0603: importedModel("C98220", "6bd5cd867e9542ebae21caaf5d2d4c4d", -0.01, 90),
  c0603: importedModel("C77055", "ac9b32e974bc448eab36b1293f859dcb", -0.4),
  c1206: importedModel("C77095", "c6790e9475e1483991d2c64340b24e96", -0.65),
  c1210: importedModel("C21397", "0f62590f50b54fa48364a4157b2b6286", -1.25),
  sod323: importedModel("C124205", "7459fe65e23146c0a8d836e46a0add72"),
  sma: importedModel("C85098", "972d26354d034239a6c09eb6538bb96b", -0.1),
  smb: importedModel("C129585", "dfcbf83754944015b911a9e368f2919e", -0.1),
  fuse: importedModel("C13982", "7fd7f90ca3ad4eb69fac3d6fa5526814", -1.35),
  sot23: importedModel("C33002", "229b69761e2c45dba6a83d8866dec72d", -0.048939),
  dcu8: importedModel("C70285", "8d74239684c249c491a8d7817d4618b2", 0, 180),
  tssop14: importedModel("C465737", "5377177da492449fa1a3111d646cac17", -0.069083),
  hssop14: importedModel("C475505", "69a24736388b4244b0737bbc9ab20e8a", -0.7, -90),
  hssop16: importedModel("C544399", "d4db5918918043f092f303406a6e9440", -0.65, -90),
  terminal: {
    ...importedModel("C157931", "62676bb5af5f42e6aed373b0523397e0", 0, 180),
    modelOriginPosition: { x: 0, y: 3.465, z: 0 },
  },
  rp2040: importedModel("C2040", "76b360a9d4c54384a4e47d7e5af156df", -0.02),
  flash: importedModel("C131025", "4652e19b90fa4dbb8662aa4cba61a532", -0.069425, -90),
  ldo: importedModel("C51118", "6d166d1d6c064b99aa79465714e989c1", -0.15, -90),
  crystal: importedModel("C20625731", "02485e56ba8d4732a26526d2983fc729"),
  usbDataEsd: importedModel("C7519", "229b69761e2c45dba6a83d8866dec72d", -0.048939),
  usbPowerEsd: importedModel("C19224", "5284e5723bda45e1a33dc55b8531c926"),
  murata100nF: importedModel("C71629", "32fe2cf9314f444ca2785a33c2db7189", -0.25),
  murata1uF: importedModel("C76999", "32fe2cf9314f444ca2785a33c2db7189", -0.25),
  murata15pF: importedModel("C76950", "32fe2cf9314f444ca2785a33c2db7189", -0.25),
  yageo1k0402: importedModel("C106235", "026a4a15ab5c4a92ac0e421d6d013717"),
  yageo27r0402: importedModel("C138021", "026a4a15ab5c4a92ac0e421d6d013717"),
  pts636: {
    glbUrl: pts636Model,
    modelBoardNormalDirection: "y+" as const,
    modelUnitToMmScale: 1000,
    modelOriginPosition: { x: 0, y: 0, z: 0 },
  },
}
