import json
import network
import ntptime
import socket
import time

import secrets
from epd2in13 import EPD_2in13_V4_Portrait

BOILER_ENTITY = getattr(secrets, "BOILER_ENTITY", getattr(secrets, "ENTITY_ID", "sensor.example_boiler_temperature"))
OUTDOOR_TEMP_ENTITY = getattr(secrets, "OUTDOOR_TEMP_ENTITY", "sensor.example_outdoor_temperature")
OUTDOOR_HUMIDITY_ENTITY = getattr(secrets, "OUTDOOR_HUMIDITY_ENTITY", "sensor.example_humidity")
THERMOSTAT_ENTITY = getattr(secrets, "THERMOSTAT_ENTITY", "climate.example_thermostat")

BOILER_TITLE = getattr(secrets, "BOILER_TITLE", "Boiler")
OUTDOOR_TITLE = getattr(secrets, "OUTDOOR_TITLE", "Weather")
ROOM_TITLE = getattr(secrets, "ROOM_TITLE", "Room")
MIN_POLL_INTERVAL_SECONDS = 180
MIN_REFRESH_INTERVAL_MS = 180 * 1000
DAILY_REFRESH_INTERVAL_MS = 23 * 60 * 60 * 1000

DIGIT_FONT = {
    "0": ("0011110", "0111110", "1100011", "1100011", "1100011", "1100011", "1100011", "0111110", "0011110"),
    "1": ("0001100", "0011100", "0111100", "0001100", "0001100", "0001100", "0001100", "0001100", "0011111"),
    "2": ("0111110", "1100011", "0000011", "0000110", "0001100", "0011000", "0110000", "1100000", "1111111"),
    "3": ("1111110", "0000011", "0000011", "0011110", "0000011", "0000011", "0000011", "0000011", "1111110"),
    "4": ("0000110", "0001110", "0011110", "0110110", "1100110", "1111111", "0001110", "0001110", "0001110"),
    "5": ("1111111", "1100000", "1100000", "1111110", "0000011", "0000011", "0000011", "1100011", "0111110"),
    "6": ("0011110", "0110000", "1100000", "1111110", "1100011", "1100011", "1100011", "1100011", "0111110"),
    "7": ("1111111", "0000011", "0000110", "0001100", "0011000", "0011000", "0011000", "0011000", "0011000"),
    "8": ("0111110", "1100011", "1100011", "1100011", "0111110", "1100011", "1100011", "1100011", "0111110"),
    "9": ("0111110", "1100011", "1100011", "1100011", "0111111", "0000011", "0000011", "0000110", "0111100"),
    ".": ("0000000", "0000000", "0000000", "0000000", "0000000", "0000000", "0000000", "0110000", "0110000"),
    ":": ("0000000", "0011000", "0011000", "0000000", "0000000", "0000000", "0011000", "0011000", "0000000"),
    "/": ("0000001", "0000011", "0000110", "0001100", "0011000", "0110000", "1100000", "1000000", "0000000"),
    "-": ("0000000", "0000000", "0000000", "0000000", "1111111", "0000000", "0000000", "0000000", "0000000"),
}


def connect_wifi(wlan):
    wlan.active(True)
    if wlan.isconnected():
        print("Wi-Fi connected:", wlan.ifconfig()[0])
        return

    wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
    deadline = time.ticks_add(time.ticks_ms(), 20000)
    while not wlan.isconnected():
        if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
            raise OSError("Wi-Fi connection timed out")
        time.sleep_ms(250)
    print("Wi-Fi connected:", wlan.ifconfig()[0])


def sync_clock():
    if not hasattr(secrets, "TIMEZONE_OFFSET_SECONDS"):
        timezone_offset = 2 * 60 * 60
    else:
        timezone_offset = int(secrets.TIMEZONE_OFFSET_SECONDS)

    ntptime.host = secrets.NTP_HOST

    try:
        ntptime.settime()
        print("Clock synchronized via NTP")
    except Exception as error:
        print("NTP sync failed:", error)

    return timezone_offset


def format_last_update(epoch_seconds, timezone_offset):
    if epoch_seconds is None:
        return "--:--", "--/--/--"

    local = time.localtime(epoch_seconds + timezone_offset)
    clock = "{:02d}:{:02d}".format(local[3], local[4])
    date = "{:02d}/{:02d}/{:02d}".format(local[2], local[1], local[0] % 100)
    return clock, date


def wait_until_next_poll(interval_seconds):
    time.sleep(interval_seconds)


def fetch_entity(entity_id):
    address = socket.getaddrinfo(
        secrets.HA_HOST, secrets.HA_PORT, 0, socket.SOCK_STREAM
    )[0][-1]
    client = socket.socket()
    client.settimeout(8)

    try:
        client.connect(address)
        request = (
            "GET /api/states/{} HTTP/1.1\r\n"
            "Host: {}:{}\r\n"
            "Authorization: Bearer {}\r\n"
            "Connection: close\r\n\r\n"
        ).format(
            entity_id,
            secrets.HA_HOST,
            secrets.HA_PORT,
            secrets.HA_TOKEN,
        )
        client.send(request.encode())

        response = b""
        while True:
            chunk = client.recv(512)
            if not chunk:
                break
            response += chunk
    finally:
        client.close()

    headers, separator, body = response.partition(b"\r\n\r\n")
    if not separator:
        raise OSError("Invalid response from Home Assistant")

    status = headers.split(b"\r\n", 1)[0].split()
    if len(status) < 2 or status[1] != b"200":
        code = status[1].decode() if len(status) > 1 else "unknown"
        raise OSError("Home Assistant HTTP " + code)

    return json.loads(body.decode())


def fetch_dashboard():
    entities = (
        ("boiler", BOILER_ENTITY),
        ("outdoor", OUTDOOR_TEMP_ENTITY),
        ("humidity", OUTDOOR_HUMIDITY_ENTITY),
        ("thermostat", THERMOSTAT_ENTITY),
    )
    dashboard = {}
    for name, entity_id in entities:
        try:
            dashboard[name] = fetch_entity(entity_id)
        except Exception as error:
            print("Entity update failed ({}): {}".format(name, error))
            dashboard[name] = None
    return dashboard


def entity_value(entity, attribute=None):
    if entity is None:
        return "--"

    if attribute is None:
        value = entity.get("state", "--")
    else:
        value = entity.get("attributes", {}).get(attribute, "--")

    if value is None or str(value).lower() in ("unknown", "unavailable"):
        return "--"
    return str(value)


def entity_unit(entity, default=""):
    if entity is None:
        return default
    attributes = entity.get("attributes", {})
    unit = attributes.get("unit_of_measurement")
    if unit is None:
        unit = attributes.get("temperature_unit", default)
    unit = str(unit)
    if unit in ("°C", "℃"):
        return "C"
    if unit == "°F":
        return "F"
    return unit if unit else default


def format_number(value, decimals=1):
    if value == "--":
        return value
    try:
        number = float(value)
        if decimals == 0:
            return "{}".format(round(number))
        return "{:.1f}".format(number)
    except (ValueError, TypeError):
        return value.replace(",", ".")


def dashboard_values(dashboard):
    if dashboard is None:
        dashboard = {}

    boiler = dashboard.get("boiler")
    outdoor = dashboard.get("outdoor")
    humidity = dashboard.get("humidity")
    thermostat = dashboard.get("thermostat")
    attributes = thermostat.get("attributes", {}) if thermostat else {}

    boiler_value = format_number(entity_value(boiler))
    boiler_unit = entity_unit(boiler, "C")

    outdoor_value = format_number(entity_value(outdoor))
    outdoor_unit = entity_unit(outdoor, "C")

    humidity_value = format_number(entity_value(humidity), 0)
    humidity_unit = entity_unit(humidity, "%")

    room_value = format_number(entity_value(thermostat, "current_temperature"))
    room_unit = entity_unit(thermostat, "C")

    mode = entity_value(thermostat).lower()
    action = str(attributes.get("hvac_action", "")).lower()
    if mode == "off":
        thermostat_status = "OFF"
    elif mode in ("--", "unknown", "unavailable"):
        thermostat_status = "--"
    elif action == "heating":
        thermostat_status = "HEAT"
    else:
        thermostat_status = "ON"

    return (
        boiler_value, boiler_unit, outdoor_value, outdoor_unit,
        humidity_value, humidity_unit, room_value, room_unit,
        thermostat_status,
    )


def scaled_text_width(text, scale):
    width = 0
    for character in text:
        glyph = DIGIT_FONT.get(character, DIGIT_FONT["-"])
        width += (len(glyph[0]) + 1) * scale
    return max(0, width - scale)


def draw_scaled_text(epd, text, x, y, scale):
    cursor_x = x
    for character in text:
        glyph = DIGIT_FONT.get(character, DIGIT_FONT["-"])
        for row_index, row in enumerate(glyph):
            for column_index, pixel in enumerate(row):
                if pixel == "1":
                    epd.fill_rect(
                        cursor_x + column_index * scale,
                        y + row_index * scale,
                        scale,
                        scale,
                        0x00,
                    )
        cursor_x += (len(glyph[0]) + 1) * scale


def draw_temperature_unit(epd, x, y, unit):
    if unit in ("C", "F"):
        epd.rect(x, y + 1, 4, 4, 0x00)
        epd.text(unit, x + 7, y, 0x00)
    else:
        epd.text(unit[:2], x, y, 0x00)


def draw_measurement(epd, value, unit, x, y, max_width, scale=1):
    value_width = scaled_text_width(value, scale)
    unit_width = len(unit) * 8

    if value_width + 3 + unit_width > max_width:
        scale = 1
        value_width = scaled_text_width(value, scale)

    draw_scaled_text(epd, value, x, y, scale)
    unit_y = y + (9 * scale) - 8
    epd.text(unit, x + value_width + 3, unit_y, 0x00)


def draw_screen(epd, dashboard=None, last_update=None, timezone_offset=0):
    values = dashboard_values(dashboard)
    (boiler, boiler_unit, outdoor, outdoor_unit, humidity, humidity_unit,
     room, room_unit, thermostat_status) = values

    epd.fill(0xFF)
    epd.fill_rect(0, 0, 122, 22, 0x00)
    epd.text("Home", 5, 7, 0xFF)

    epd.text(BOILER_TITLE, 6, 30, 0x00)
    epd.hline(6, 41, 110, 0x00)
    epd.rect(4, 46, 114, 51, 0x00)

    boiler_width = scaled_text_width(boiler, 2)
    block_width = boiler_width + 5 + 13
    boiler_x = max(7, (122 - block_width) // 2)
    draw_scaled_text(epd, boiler, boiler_x, 60, 2)
    draw_temperature_unit(epd, boiler_x + boiler_width + 5, 69, boiler_unit)

    epd.hline(4, 105, 114, 0x00)
    epd.text(OUTDOOR_TITLE, 5, 113, 0x00)

    outdoor_column_x = 4
    outdoor_column_width = 74
    humidity_column_x = 82
    humidity_column_width = 36
    outdoor_scale = 2
    outdoor_width = scaled_text_width(outdoor, outdoor_scale)
    if outdoor_width + 3 + len(outdoor_unit) * 8 > outdoor_column_width:
        outdoor_scale = 1
        outdoor_width = scaled_text_width(outdoor, outdoor_scale)
    outdoor_x = outdoor_column_x + max(
        0,
        (outdoor_column_width - outdoor_width - 3 - len(outdoor_unit) * 8) // 2,
    )
    weather_baseline = 148
    outdoor_y = weather_baseline - 9 * outdoor_scale
    draw_measurement(
        epd, outdoor, outdoor_unit, outdoor_x, outdoor_y,
        outdoor_column_width, outdoor_scale,
    )

    humidity_width = scaled_text_width(humidity, 1)
    humidity_x = humidity_column_x + max(
        0,
        (humidity_column_width - humidity_width - 3 - len(humidity_unit) * 8) // 2,
    )
    humidity_y = weather_baseline - 9
    draw_measurement(
        epd, humidity, humidity_unit, humidity_x, humidity_y,
        humidity_column_width, 1,
    )

    epd.hline(4, 157, 114, 0x00)
    epd.text(ROOM_TITLE, 5, 166, 0x00)
    room_width = scaled_text_width(room, 2)
    room_x = 5
    draw_scaled_text(epd, room, room_x, 185, 2)
    draw_temperature_unit(epd, room_x + room_width + 3, 191, room_unit)

    status_box_x = 99
    status_box_width = 18
    status_box_height = len(thermostat_status) * 8 + 4
    status_box_y = 176 + (36 - status_box_height) // 2
    epd.fill_rect(status_box_x, status_box_y, status_box_width, status_box_height, 0x00)
    for index, character in enumerate(thermostat_status):
        epd.text(character, status_box_x + 5, status_box_y + 2 + index * 8, 0xFF)

    epd.text("Last Update", 5, 222, 0x00)
    clock, date = format_last_update(last_update, timezone_offset)
    timestamp_width = scaled_text_width(clock, 1) + 8 + scaled_text_width(date, 1)
    timestamp_x = max(5, (122 - timestamp_width) // 2)
    draw_scaled_text(epd, clock, timestamp_x, 238, 1)
    timestamp_x += scaled_text_width(clock, 1) + 8
    draw_scaled_text(epd, date, timestamp_x, 238, 1)

    epd.display(epd.buffer)


def main():    
    epd = EPD_2in13_V4_Portrait()
    epd.sleep()
    wlan = network.WLAN(network.STA_IF)
    last_frame = None
    last_refresh = None
    panel_awake = False
    clock_synced = False
    timezone_offset = 0
    last_update = None
    poll_interval = max(
        MIN_POLL_INTERVAL_SECONDS,
        int(secrets.POLL_INTERVAL_SECONDS),
    )

    while True:
        try:
            connect_wifi(wlan)
            if not clock_synced:
                timezone_offset = sync_clock()
                clock_synced = True
            dashboard = fetch_dashboard()
            last_update = time.time()
            frame = dashboard_values(dashboard)
            now = time.ticks_ms()
            refresh_age = (
                time.ticks_diff(now, last_refresh)
                if last_refresh is not None else None
            )
            values_changed = frame != last_frame
            refresh_interval_passed = (
                refresh_age is None
                or refresh_age >= MIN_REFRESH_INTERVAL_MS
            )
            daily_refresh_due = (
                refresh_age is None
                or refresh_age >= DAILY_REFRESH_INTERVAL_MS
            )

            if daily_refresh_due or (values_changed and refresh_interval_passed):
                epd.init()
                panel_awake = True
                draw_screen(epd, dashboard, last_update, timezone_offset)
                epd.sleep()
                panel_awake = False
                last_refresh = time.ticks_ms()
                last_frame = frame
                print("Displayed dashboard:", frame)
        except Exception as error:
            print("Update failed: {}".format(error))
            if panel_awake:
                try:
                    epd.sleep()
                except Exception as sleep_error:
                    print("Display sleep failed:", sleep_error)
                panel_awake = False

        wait_until_next_poll(poll_interval)


if __name__ == "__main__":
    main()