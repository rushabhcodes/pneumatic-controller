# RP2040 firmware

The bare RP2040 on P0.2 uses Arduino-Pico 4.6.0 with 2 MB of W25Q16JV flash and the Pico SDK USB CDC stack. Open the serial endpoint with DTR asserted. The 115200 port setting is conventional for CDC. With the 12 V cable disconnected, hold BOOT, tap RESET, then release BOOT when the RPI-RP2 volume appears. Copy the [P0.2 UF2](../dist/pneumatic-controller-p02.uf2), then open the CDC endpoint.

```sh
arduino-cli core update-index --additional-urls https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json
arduino-cli core install rp2040:rp2040@4.6.0 --additional-urls https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json
arduino-cli compile --fqbn 'rp2040:rp2040:generic:flash=2097152_0,boot2=boot2_w25q080_4_padded_checksum,usbstack=picosdk' --output-dir build/rp2040 firmware/PneumaticController
```

A request is one ASCII line, `id VERB\n` or `id VERB ms\n`. IDs increase from 1 through 4294967295 within a boot, including across USB reconnections. Keep the next ID in the same host process if the cable is temporarily removed. Initialize a fresh ID sequence after BOOTSEL or a confirmed MCU reset. CRLF is accepted. Decimal durations are 1 through 2000 ms. Replies and cycle records are newline-delimited JSON.

| Command | Effect |
| --- | --- |
| `1 STATUS` | Reports controller state, independent valve and USB/logic health, watchdog, pressure contact and approximate per-coil current. The last accepted spray record follows if available. |
| `2 HEARTBEAT` | Begins or maintains host supervision. Send every 100 ms with a fresh ID. |
| `3 ARM` | Requests one cycle. Requires a recent heartbeat, valid power and an open, vented downstream contact. Wait for the command reply and keep sending heartbeats. |
| `4 PUFF 100` | Commands AIR for 100 ms with PILOT off. |
| `4 SPRAY 100` | Alternative to the dry example. Gives 100 ms of requested electrical PILOT dwell after preflow and qualified pressure. |
| `5 STOP` | Commands both outputs off immediately in every state. A duplicated ID returns `stale_id_stopped` and still shuts down. An existing fault stays latched. |
| `6 CLEAR_FAULT` | Clears the latched fault after inputs recover and pressure vents. A new heartbeat and ARM are required. |

After a completed cycle, firmware returns to disarmed idle. Send a new ARM before each cycle. Keep the platform and USB host available through preflow, pilot and postflow. Maintain one incrementing ID sequence for heartbeat and all commands. GPIO request timestamps are RP2040 milliseconds modulo 2³². Pressure is a contact reading and current is estimated from the driver CS signal. Measure valve motion and liquid deposition at the nozzle separately. Blank events are reported as JSON `null`. Completed accepted cycle records live in RAM. Record replies and asynchronous cycle messages on the PC before loss of power. If the RP2040 stays powered after USB loss, the last accepted record is available through STATUS after reconnect.

The main loop services power, contact, watchdog status and output updates ahead of CDC input. It kicks the external hardware watchdog from the checked loop every 50 ms. The host heartbeat timeout is 300 ms.
