import { mkdir, writeFile } from "node:fs/promises"
import { parts, mountHoles, boardSize } from "../index.circuit"

await mkdir("dist", {recursive:true})
const title = (x:number,y:number,text:string) => `<text x="${x}" y="${y}" class="title">${text}</text>`
const note = (x:number,y:number,text:string) => `<text x="${x}" y="${y}">${text}</text>`
const circle = (x:number,y:number,r:number) => `<circle cx="${x}" cy="${y}" r="${r}"/>`
const rect = (x:number,y:number,w:number,h:number,classes = "") =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" class="${classes}"/>`
const segment = (x1:number,y1:number,x2:number,y2:number) => `<path d="M${x1},${y1} L${x2},${y2}"/>`
const dimension = (x1:number,y1:number,x2:number,y2:number,x:number,y:number,value:string) =>
  `<path d="M${x1},${y1} L${x2},${y2}" class="dimension"/>${note(x,y,value)}`
const svg = (width:number,height:number,content:string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${width}mm" height="${height}mm" viewBox="0 0 ${width} ${height}">
  <defs><marker id="head" markerWidth="3" markerHeight="3" refX="2.7" refY="1.5" orient="auto-start-reverse"><path d="M0,0 L3,1.5 L0,3Z" class="arrow"/></marker></defs>
  <style>path,rect,circle{stroke:#142632;stroke-width:.22;fill:none}
  text{font-family:DejaVu Sans,sans-serif;font-size:2.6px;fill:#142632}.title{font-weight:bold;font-size:3.5px}
  .dimension{marker-start:url(#head);marker-end:url(#head)}.arrow{fill:#142632;stroke:none}
  .sheet{fill:#fff;stroke:none}.port{fill:#d7ecef}.cover{stroke-dasharray:1.3 1;stroke:#728596}.water{fill:#acdae2}
  .air{stroke:#257797;stroke-width:.55}.pilot{stroke:#5b397d;stroke-width:.55}
  </style><rect class="sheet" width="${width}" height="${height}"/>${content}</svg>\n`

const boardX = 50, boardY = 46
const pcb = [
  title(7,8,"P0.2 PCB and PILOT fit template"),
  note(7,13,"Print at 100%. Check the printed rule before transferring any dimensions."),
  rect(boardX-34,boardY-26,boardSize.width,boardSize.height),
  ...mountHoles.map(([x,y]) => circle(boardX+x, boardY-y, 1.6)),
  ...mountHoles.map(([x,y]) => `<circle cx="${boardX+x}" cy="${boardY-y}" r="2.9" class="cover"/>`),
  ...parts.filter(p => p.manual).map(p => `<g transform="translate(${boardX+p.x},${boardY-p.y}) rotate(${-(p.rotation ?? 0)})">${rect(-p.land.width/2,-p.land.height/2-(p.land.bodyY ?? 0),p.land.width,p.land.height,"port")}</g>`),
  title(23,36,"USB-C"),
  note(63,32,"AIR"),
  note(62,47,"PILOT"),
  note(63,62,"12 V"),
  note(43,32,"PRESS"),
  dimension(16,77,84,77,44,75.3,"68"),
  dimension(11,20,11,72,6,48,"52"),
  note(16,82,"4 × Ø3.2 | 60 × 44.5 pitch | 1.6 substrate"),
  note(16,87,"Dashed circles are Ø5.8 screw-head envelopes."),
  note(16,92,"Wire access is to the right and above. USB exits left."),
  note(16,97,"Reserve 20 mm beyond sockets for plugs and bends."),
  note(16,102,"Keep lid cutouts open at all four marked edges."),
  title(99,23,"AirTAC 3V1-06 pilot mounting face"),
  note(99,29,"Thread options and coil tail must be checked on the sample."),
  rect(115,38,30,23),
  circle(122.5,49.5,2),circle(137.5,49.5,2),
  dimension(122.5,46,137.5,46,128,44.5,"15"),
  dimension(115,67,145,67,128,65.5,"30"),
  dimension(151,38,151,61,153,50,"23"),
  note(101,73,"2 × M4 × 0.7, tapped 6 mm maximum per drawing"),
  title(99,83,"Prototype bracket drilling sketch"),
  rect(115,88,43,22),
  circle(129,99,2.25),circle(144,99,2.25),
  note(162,96,"2 × Ø4.5"),
  note(162,102,"15 mm pitch"),
  dimension(115,114,158,114,134,112.5,"43"),
  note(99,120,"Brkt: 2 mm aluminum, flat plate. Frame holes TBD."),
  note(99,125,"Valve midpoint and axial access must be checked."),
  note(99,130,"Exhaust hardware envelope and AIR valve fit TBD."),
  segment(16,117,66,117),segment(16,114,16,120),segment(66,114,66,120),
  note(34,122,"50 mm print check"),
].join("\n")

const section = [
  title(9,10,"Downward water-test station section"),
  note(9,15,"Schematic arrangement. Fitting, shield and standoff dimensions require a physical fit check."),
  rect(18,22,63,53,"cover"),note(20,28,"DRY SIDE"),
  rect(24,33,47,17,"port"),note(28,41,"Removable controller"),
  note(28,46,"4 standoffs + service cover"),
  rect(25,58,16,11,"port"),note(26,65,"AIR NC"),
  rect(52,58,17,11,"port"),note(53,65,"PILOT NC"),
  note(7,56,"Filter/regulator"),
  `<path d="M10,63 H25 M41,63 H45 V85 H104 V67 H111 M104,67 H100" class="air"/>`,
  `<path d="M10,72 H59 V69 M69,63 H77 V77 H105 V72 H111" class="pilot"/>`,
  note(18,78,"Separate pilot regulator"),
  note(49,55,"3/2 exhaust ↓"),
  `<path d="M64,58 V56" class="pilot"/>`,
  rect(82,25,2,53),note(86,29,"Splash shield"),
  rect(113,32,15,18,"water"),note(130,40,"Vented upright cup"),
  `<path d="M120,50 V62" class="air"/>`,
  rect(111,62,20,12,"port"),note(134,68,"Dual-port head"),
  `<path d="M116,74 L122,81 L126,74" />`,
  rect(94,63,6,8,"port"),note(86,60,"NO pressure switch"),
  `<path d="M122,81 L109,103 H136Z" class="cover"/>`,
  note(133,99,"Overspray envelope"),
  rect(104,103,38,2),note(143,105,"Water test card"),
  dimension(154,81,154,102,156,92,"30 / 50 / 75 mm"),
  note(10,111,"Short valve lines. Place pressure sensing close to the atomizing port."),
  note(10,116,"Provide a block/vent upstream and keep both coil connectors accessible."),
].join("\n")

const placementStudies = [
  title(9,11,"Placement studies"),
  note(9,17,"Board blocks and cable access. Layouts shown schematically."),
  title(9,30,"A. Same-edge cable entry"),
  rect(9,44,75,46), segment(9,46,84,46),
  rect(15,47,13,6,"port"),note(15,57,"USB"),
  rect(33,47,14,6,"port"),note(33,57,"12 V"),
  rect(52,47,15,6,"port"),note(52,57,"AIR / PILOT"),
  rect(22,65,19,8,"port"),note(23,70,"MCU"),
  rect(52,67,24,9,"port"),note(53,73,"Drivers"),
  note(13,85,"Service access on one edge"),
  `<path d="M21,47 V37 M40,47 V37 M60,47 V37" class="air"/>`,
  note(9,99,"Coil and USB harnesses share the service edge."),
  note(9,104,"The power return crosses the sensing corridor."),
  title(107,30,"B. Split-edge cable entry"),
  rect(108,44,68,52), rect(109,62,15,15,"port"),
  note(110,71,"USB"),
  rect(143,45,13,6,"port"),note(139,56,"PRESS"),
  rect(164,53,11,7,"port"),note(157,58,"AIR"),
  rect(164,66,11,7,"port"),note(153,71,"PILOT"),
  rect(164,80,11,7,"port"),note(157,85,"12 V"),
  rect(137,66,12,8,"port"),note(138,71,"Logic"),
  `<path d="M108,69 H99 M149,44 V36 M176,56 H185 M176,69 H185 M176,83 H185" class="air"/>`,
  note(107,104,"Selected. Short power and coil return paths."),
  note(107,109,"Independent USB, coil and pressure access."),
].join("\n")

await Promise.all([
  writeFile("dist/fit-template.svg",svg(190,137,pcb)),
  writeFile("dist/station-section.svg",svg(190,123,section)),
  writeFile("dist/placement-studies.svg",svg(190,118,placementStudies)),
])
