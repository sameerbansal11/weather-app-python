#!/usr/bin/env python3
"""
Weather App - Python CLI
Author: Sameer Bansal | SRM Institute of Science and Technology
Uses: OpenWeatherMap API (Free tier)
"""

import json
import sys
import os
from datetime import datetime

try:
    import urllib.request
    import urllib.parse
    import urllib.error
except ImportError:
    print("urllib not available")
    sys.exit(1)

# ── CONFIG ────────────────────────────────────────────────────────────────────
API_KEY = API_KEY = (
    "8afdfe690afa4cbceee52e61bbc41731"  # line 13 of weather_app.py # <-- Replace with your free key from openweathermap.org
)
BASE_URL = "https://api.openweathermap.org/data/2.5"
UNITS = "metric"  # metric = Celsius | imperial = Fahrenheit

# ── WEATHER ICONS (ASCII) ──────────────────────────────────────────────────────
ICONS = {
    "Clear": "☀️ ",
    "Clouds": "☁️ ",
    "Rain": "🌧️ ",
    "Drizzle": "🌦️ ",
    "Thunderstorm": "⛈️ ",
    "Snow": "❄️ ",
    "Mist": "🌫️ ",
    "Fog": "🌫️ ",
    "Haze": "🌫️ ",
    "Smoke": "🌫️ ",
}


# ── HELPERS ───────────────────────────────────────────────────────────────────
def get_icon(condition):
    return ICONS.get(condition, "🌡️ ")


def c_to_f(c):
    return round(c * 9 / 5 + 32, 1)


def wind_direction(deg):
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[round(deg / 45) % 8]


def unix_to_time(ts, offset=0):
    return datetime.utcfromtimestamp(ts + offset).strftime("%I:%M %p")


def unix_to_date(ts, offset=0):
    return datetime.utcfromtimestamp(ts + offset).strftime("%A, %d %B %Y")


def hpa_to_mmhg(hpa):
    return round(hpa * 0.750062, 1)


def separator(char="─", width=52):
    return char * width


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        code = json.loads(e.read().decode())
        return {"cod": e.code, "message": code.get("message", "HTTP Error")}
    except Exception as e:
        return {"cod": 0, "message": str(e)}


# ── CURRENT WEATHER ────────────────────────────────────────────────────────────
def show_current(city):
    url = (
        f"{BASE_URL}/weather?q={urllib.parse.quote(city)}&appid={API_KEY}&units={UNITS}"
    )
    data = fetch(url)

    if str(data.get("cod")) != "200":
        print(f"\n  ❌  Error: {data.get('message','Unknown error')}")
        print("  Tip: Check city name or API key.\n")
        return

    name = data["name"]
    country = data["sys"]["country"]
    tz_off = data.get("timezone", 0)
    cond = data["weather"][0]["main"]
    desc = data["weather"][0]["description"].capitalize()
    icon = get_icon(cond)
    temp = data["main"]["temp"]
    feels = data["main"]["feels_like"]
    t_min = data["main"]["temp_min"]
    t_max = data["main"]["temp_max"]
    humid = data["main"]["humidity"]
    pressure = data["main"]["pressure"]
    vis = data.get("visibility", 0) / 1000
    wind_s = data["wind"]["speed"]
    wind_d = wind_direction(data["wind"].get("deg", 0))
    clouds = data["clouds"]["all"]
    sunrise = unix_to_time(data["sys"]["sunrise"], tz_off)
    sunset = unix_to_time(data["sys"]["sunset"], tz_off)
    local_t = unix_to_date(data["dt"], tz_off)

    print()
    print(separator("═"))
    print(f"  {icon} {name}, {country}  —  {local_t}")
    print(separator("═"))
    print(f"  Condition   : {desc}")
    print(f"  Temperature : {temp}°C  ({c_to_f(temp)}°F)  |  Feels like {feels}°C")
    print(f"  Min / Max   : {t_min}°C  /  {t_max}°C")
    print(separator())
    print(f"  Humidity    : {humid}%")
    print(f"  Pressure    : {pressure} hPa  ({hpa_to_mmhg(pressure)} mmHg)")
    print(f"  Visibility  : {vis} km")
    print(f"  Wind        : {wind_s} m/s  {wind_d}")
    print(f"  Cloud Cover : {clouds}%")
    print(separator())
    print(f"  🌅 Sunrise  : {sunrise}    🌇 Sunset : {sunset}")
    print(separator("═"))
    print()


# ── 5-DAY FORECAST ─────────────────────────────────────────────────────────────
def show_forecast(city):
    url = f"{BASE_URL}/forecast?q={urllib.parse.quote(city)}&appid={API_KEY}&units={UNITS}&cnt=40"
    data = fetch(url)

    if str(data.get("cod")) != "200":
        print(f"\n  ❌  Error: {data.get('message','Unknown error')}\n")
        return

    name = data["city"]["name"]
    country = data["city"]["country"]
    tz_off = data["city"].get("timezone", 0)
    items = data["list"]

    # Group by day
    days = {}
    for item in items:
        day = unix_to_date(item["dt"], tz_off)
        if day not in days:
            days[day] = []
        days[day].append(item)

    print()
    print(separator("═"))
    print(f"  📅  5-Day Forecast — {name}, {country}")
    print(separator("═"))

    for i, (day, entries) in enumerate(list(days.items())[:5]):
        temps = [e["main"]["temp"] for e in entries]
        conds = [e["weather"][0]["main"] for e in entries]
        main_c = max(set(conds), key=conds.count)
        icon = get_icon(main_c)
        t_lo = min(temps)
        t_hi = max(temps)
        humid = round(sum(e["main"]["humidity"] for e in entries) / len(entries))
        rain = sum(e.get("rain", {}).get("3h", 0) for e in entries)
        desc = entries[len(entries) // 2]["weather"][0]["description"].capitalize()
        print(f"  {icon} {day}")
        print(
            f"     {desc}  |  🌡 {t_lo}°C – {t_hi}°C  |  💧 {humid}%  |  🌧 {rain:.1f}mm"
        )
        if i < 4:
            print(separator("·"))
    print(separator("═"))
    print()


# ── MULTI-CITY COMPARE ────────────────────────────────────────────────────────
def compare_cities(cities):
    results = []
    for city in cities:
        url = f"{BASE_URL}/weather?q={urllib.parse.quote(city.strip())}&appid={API_KEY}&units={UNITS}"
        d = fetch(url)
        if str(d.get("cod")) == "200":
            results.append(
                {
                    "city": f"{d['name']}, {d['sys']['country']}",
                    "temp": d["main"]["temp"],
                    "feels": d["main"]["feels_like"],
                    "humid": d["main"]["humidity"],
                    "wind": d["wind"]["speed"],
                    "cond": d["weather"][0]["description"].capitalize(),
                    "icon": get_icon(d["weather"][0]["main"]),
                }
            )

    if not results:
        print("  ❌  No valid cities found.\n")
        return

    print()
    print(separator("═"))
    print(f"  🏙️  City Comparison  ({UNITS.capitalize()})")
    print(separator("═"))
    print(
        f"  {'City':<22} {'Temp':>6}  {'Feels':>6}  {'Humid':>6}  {'Wind':>7}  Condition"
    )
    print(separator())
    for r in results:
        print(
            f"  {r['icon']}{r['city']:<20} {r['temp']:>5.1f}°  {r['feels']:>5.1f}°  {r['humid']:>5}%  {r['wind']:>5}m/s  {r['cond']}"
        )
    print(separator("═"))
    print()


# ── MENU ──────────────────────────────────────────────────────────────────────
def print_menu():
    print()
    print(separator("═"))
    print("  🌤️  WEATHER APP — Python CLI by Sameer Bansal")
    print("      SRM Institute of Science and Technology")
    print(separator("═"))
    print("  1.  Current weather for a city")
    print("  2.  5-Day forecast for a city")
    print("  3.  Compare multiple cities")
    print(
        "  4.  Change units  (current: {})".format(
            "Celsius °C" if UNITS == "metric" else "Fahrenheit °F"
        )
    )
    print("  0.  Exit")
    print(separator("═"))


def change_units():
    global UNITS
    UNITS = "imperial" if UNITS == "metric" else "metric"
    label = "Fahrenheit °F" if UNITS == "imperial" else "Celsius °C"
    print(f"\n  ✅  Units changed to {label}\n")


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    global API_KEY
    # Allow API key from env variable
    API_KEY = os.getenv("OPENWEATHER_API_KEY", API_KEY)

    if API_KEY == "your_api_key_here":
        print()
        print("  ⚠️  No API key set!")
        print("  1. Go to https://openweathermap.org/api")
        print("  2. Sign up FREE → My API Keys → copy your key")
        print("  3. Run:  export OPENWEATHER_API_KEY=your_key_here")
        print("     OR edit API_KEY at the top of this file")
        print()
        ans = input("  Enter your API key now (or press Enter to exit): ").strip()
        if not ans:
            sys.exit(0)
        API_KEY = ans

    while True:
        print_menu()
        choice = input("  Enter choice: ").strip()

        if choice == "1":
            city = input("  Enter city name (e.g. Mumbai): ").strip()
            if city:
                show_current(city)

        elif choice == "2":
            city = input("  Enter city name (e.g. Chennai): ").strip()
            if city:
                show_forecast(city)

        elif choice == "3":
            raw = input(
                "  Enter cities separated by commas (e.g. Mumbai,Delhi,Chennai): "
            ).strip()
            if raw:
                cities = [c.strip() for c in raw.split(",") if c.strip()]
                if cities:
                    compare_cities(cities)

        elif choice == "4":
            change_units()

        elif choice == "0":
            print("\n  👋  Goodbye! Stay weather-ready.\n")
            sys.exit(0)

        else:
            print("\n  Invalid choice, try again.\n")


if __name__ == "__main__":
    main()
