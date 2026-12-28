#!/usr/bin/env bash
set -euo pipefail
mkdir -p build
"${CXX:-g++}" -std=c++17 -Wall -Wextra -Werror firmware/PneumaticController/controller.cpp \
  firmware/tests/controller_test.cpp -o build/controller-test
build/controller-test
bun test pcb/interlock.test.ts
