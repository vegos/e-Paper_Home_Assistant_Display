# e-Paper Display for Home Assistant  
  
A standalone e-paper display that shows Home Assistant readings at a glance.  
It connects to Home Assistant over your local Wi-Fi network and displays
temperatures, humidity, and thermostat status. It runs MicroPython on a
Raspberry Pi Pico 2 W and uses a 2.13-inch monochrome Waveshare
Pico-ePaper-2.13 V4 panel.  
  
![Powered-on e-paper dashboard in its orange 3D-printed enclosure](./images/R1002979.JPG)


## Hardware and Software

| Component | Used | Reference |
| --- | --- | --- |
| Microcontroller | Raspberry Pi Pico 2 W | [Product page](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) |
| Display | Waveshare Pico-ePaper-2.13, V4-compatible monochrome panel | [Product page](https://www.waveshare.com/pico-epaper-2.13.htm) |
| Firmware | MicroPython for Raspberry Pi Pico 2 W (RP2 port) | [Official firmware downloads](https://micropython.org/download/RPI_PICO2_W/) |
| IDE/uploader | Thonny | [thonny.org](https://thonny.org/) |
| Display driver | Waveshare V4 MicroPython driver, included as `epd2in13.py` | [Upstream source](https://github.com/waveshareteam/Pico_ePaper_Code/blob/main/python/Pico_ePaper-2.13_V4.py) |
   
![Inside the enclosre](./images/R1002982.JPG)  
  
The Pico connects to Home Assistant over Wi-Fi and uses its REST API on the
local network. The setup requires a Home Assistant long-lived access token and
an NTP server reachable from the Pico. The API connection is plain HTTP, so
keep it on a trusted LAN. No external Python packages need to be installed on
the Pico; the application uses MicroPython modules and the included display
driver.

## 3D-printed enclosure

The [enclosure folder](enclosure/) contains the printable case, recessed
USB-C back cover, fit tests, and power wiring instructions.  

See [photos of the assembled enclosure](./images/).


## Dashboard

The portrait screen is divided into three information areas:

| Area | Home Assistant data | Displayed information |
| --- | --- | --- |
| Boiler / primary temperature | `sensor.example_boiler_temperature` | Sensor state and temperature unit |
| Weather | `sensor.example_outdoor_temperature`, `sensor.example_humidity` | Outdoor temperature and whole-number relative humidity |
| Room thermostat | `climate.example_thermostat` | Current room temperature and thermostat state (`HEAT`, `ON`, or `OFF`) |

The title shown for each area is configurable. Temperature readings are shown
with one decimal place; humidity is rounded to a whole number. Missing or
unavailable entity values are displayed as `--`.

## Refresh and Power

- The Pico waits at least 180 seconds after each poll completes before
  starting the next one. Use `POLL_INTERVAL_SECONDS` to increase the wait.
- The e-Paper is refreshed when a displayed value changes, subject to a minimum
  180-second interval between refreshes.
- An unchanged display is refreshed at the first successful poll once the
  current image is about 23 hours old. `Last Update` shows the poll time
  associated with the image currently on screen.
- The display controller enters sleep after an update. The Pico and Wi-Fi stay
  active between polls; this project does not put the Pico itself into sleep.

## Configuration

Create `secrets.py` by copying `secrets.py.example`. Replace the illustrative
entity IDs and titles with your own values. Edit `secrets.py`, not the example,
with your local network and Home Assistant settings.

| Setting | Purpose |
| --- | --- |
| `WIFI_SSID`, `WIFI_PASSWORD` | Wi-Fi network credentials |
| `HA_HOST`, `HA_PORT` | Home Assistant hostname/IP and API port; host has no `http://` prefix |
| `HA_TOKEN` | Long-lived access token from the Home Assistant user profile |
| `BOILER_ENTITY`, `OUTDOOR_TEMP_ENTITY`, `OUTDOOR_HUMIDITY_ENTITY`, `THERMOSTAT_ENTITY` | Entity IDs to read |
| `BOILER_TITLE`, `OUTDOOR_TITLE`, `ROOM_TITLE` | Labels rendered on screen; keep them short to fit the narrow panel |
| `POLL_INTERVAL_SECONDS` | Requested interval in seconds; the code enforces a 180-second minimum |
| `NTP_HOST` | NTP server used to set the Pico clock |
| `TIMEZONE_OFFSET_SECONDS` | Fixed local offset from UTC; daylight saving is not automatic |

For sensor entities, the dashboard reads the entity state and
`unit_of_measurement`. For the climate entity it reads `current_temperature`,
the climate state, and `hvac_action` to determine the displayed status.

The timezone offset is fixed, not daylight-saving aware. Update it when the
offset changes, or implement an automatic timezone/DST solution if required.

## Install and Run

1. Install MicroPython firmware for the Raspberry Pi Pico 2 W.
2. Copy `src/secrets.py.example` to `secrets.py` on your computer and fill in
   the settings. Keep the populated file local.
3. In Thonny, select **MicroPython (Raspberry Pi Pico)** as the interpreter.
4. Upload `main.py`, `epd2in13.py`, and `secrets.py` to the root (`/`) of the
   Pico filesystem.
5. Run `main.py` from Thonny. On boot, MicroPython also runs a root-level
   `main.py` automatically.

The Pico and Home Assistant must be reachable on the same local network. The
API connection uses plain HTTP. The example uses port 8123, and
`HA_PORT` sets the port. Use the connection only on a trusted LAN.


## Troubleshooting

- `Home Assistant HTTP 401`: check that the token is valid and copied correctly.
- `Home Assistant HTTP 404`: check that the entity ID exists in Home Assistant.
- `Wi-Fi connection timed out`: check the SSID, password, and 2.4 GHz coverage.
- Incorrect Last Update time: verify `NTP_HOST` is reachable and adjust
  `TIMEZONE_OFFSET_SECONDS` for the current season. Restart the Pico after
  fixing network access because the clock sync is tried once per boot.
- After editing local files, upload them to the Pico again; saving in the
  computer workspace does not update the Pico filesystem.

## Display Driver

`epd2in13.py` is based on the official Waveshare V4 MicroPython example for
Pico-ePaper-2.13. Its upstream MIT license notice is retained in the driver:
https://github.com/waveshareteam/Pico_ePaper_Code/blob/main/python/Pico_ePaper-2.13_V4.py

---

:copyright: 2026, Antonis Maglaras
