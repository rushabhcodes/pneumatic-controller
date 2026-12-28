#!/usr/bin/env bash
set -euo pipefail
bun scripts/render.tsx
bun scripts/catalog.ts
"${KICAD_PYTHON:-/usr/bin/python3}" scripts/kicad.py
mkdir -p dist/cam-prototype
kicad-cli pcb drc --format json --output dist/kicad-drc.json dist/pneumatic-controller.kicad_pcb
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts \
  --subtract-soldermask --output dist/cam-prototype/ dist/pneumatic-controller.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --generate-map --map-format svg \
  --output dist/cam-prototype/ dist/pneumatic-controller.kicad_pcb
"${KICAD_PYTHON:-/usr/bin/python3}" scripts/check_cam.py
bun scripts/mechanical.ts
