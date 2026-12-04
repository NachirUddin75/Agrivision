"""Weather lookups: Open-Meteo primary, MET Norway (api.met.no) + Nominatim fallback, wttr.in last-resort fallback.
No API key required; 10-minute cache.
"""
from collections import defaultdict
import logging
import re
from urllib.parse import quote
import requests
from django.core.cache import cache

logger = logging.getLogger(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
MET_NO_URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
WTTR_URL = "https://wttr.in/{city}?format=j1"
HEADERS = {"User-Agent": "Agrivision/1.0 (https://agrivision-6lcp.onrender.com)"}


class WeatherUnavailable(Exception):
    pass


def city_name(value):
    city = str(value or "").strip()
    if not 2 <= len(city) <= 80 or not re.fullmatch(r"[\w\s.,'()\-]+", city, re.UNICODE):
        raise ValueError("Enter a valid city or town (2–80 characters).")
    return city


def _json(url, params=None):
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=15)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and data.get("error"):
            raise WeatherUnavailable("Weather provider returned an invalid response.")
        return data
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Weather request failed for %s: %s", url, exc)
        raise WeatherUnavailable("Weather service is temporarily unavailable. Please retry.") from exc


def _to_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _fetch_open_meteo(city):
    geo = _json(GEOCODE_URL, {"name": city, "count": 1, "language": "en", "format": "json"})
    matches = geo.get("results") or []
    if not matches:
        raise WeatherUnavailable("Location not found. Try a nearby city or a more specific name.")
    place = matches[0]
    try:
        latitude, longitude = float(place["latitude"]), float(place["longitude"])
    except (KeyError, TypeError, ValueError) as exc:
        raise WeatherUnavailable("Weather location data is incomplete.") from exc
    raw = _json(FORECAST_URL, {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": 7,
    })
    current, daily = raw.get("current") or {}, raw.get("daily") or {}
    dates = daily.get("time") or []
    forecast = [
        {
            "date": date,
            "weather_code": (daily.get("weather_code") or [None] * len(dates))[i],
            "temperature_max_c": (daily.get("temperature_2m_max") or [None] * len(dates))[i],
            "temperature_min_c": (daily.get("temperature_2m_min") or [None] * len(dates))[i],
            "rain_mm": (daily.get("precipitation_sum") or [None] * len(dates))[i],
            "rain_probability_pct": (daily.get("precipitation_probability_max") or [None] * len(dates))[i],
        }
        for i, date in enumerate(dates[:7])
    ]
    if not forecast or not current:
        raise WeatherUnavailable("Weather data is incomplete. Try again later.")
    return {
        "location": {
            "name": place.get("name"),
            "region": place.get("admin1"),
            "country": place.get("country"),
            "latitude": latitude,
            "longitude": longitude,
        },
        "current": {
            "time": current.get("time"),
            "temperature_c": current.get("temperature_2m"),
            "humidity_pct": current.get("relative_humidity_2m"),
            "precipitation_mm": current.get("precipitation"),
            "wind_kmh": current.get("wind_speed_10m"),
            "weather_code": current.get("weather_code"),
        },
        "forecast": forecast,
        "source": "Open-Meteo",
        "timezone": raw.get("timezone"),
        "disclaimer": "Model-based weather data, not a field measurement. Verify local conditions before irrigating.",
    }


def _symbol_to_wmo_code(symbol):
    text = str(symbol or "").lower()
    if "thunder" in text:
        return 95
    if "snow" in text or "sleet" in text:
        return 71
    if "heavyrain" in text or "rain" in text:
        return 61
    if "drizzle" in text:
        return 51
    if "fog" in text:
        return 45
    if "cloudy" in text or "partlycloudy" in text:
        return 2
    return 0


def _fetch_met_no(city):
    geo_list = _json(NOMINATIM_URL, {"q": city, "format": "json", "limit": 1, "addressdetails": 1})
    if not isinstance(geo_list, list) or not geo_list:
        raise WeatherUnavailable("Location not found. Try a nearby city or a more specific name.")
    place = geo_list[0]
    lat = round(float(place["lat"]), 4)
    lon = round(float(place["lon"]), 4)
    addr = place.get("address") or {}
    place_name = addr.get("city") or addr.get("town") or addr.get("village") or place.get("name") or city
    region = addr.get("state") or ""
    country = addr.get("country") or ""

    data = _json(MET_NO_URL, {"lat": lat, "lon": lon})
    timeseries = (data.get("properties") or {}).get("timeseries") or []
    if not timeseries:
        raise WeatherUnavailable("Weather data is incomplete. Try again later.")

    first = timeseries[0]
    first_data = first.get("data") or {}
    inst = (first_data.get("instant") or {}).get("details") or {}
    next_1h = first_data.get("next_1_hours") or first_data.get("next_6_hours") or {}
    first_symbol = (next_1h.get("summary") or {}).get("symbol_code", "")
    first_rain = (next_1h.get("details") or {}).get("precipitation_amount")
    wind_ms = _to_float(inst.get("wind_speed"))

    by_day = defaultdict(list)
    for entry in timeseries:
        ts = entry.get("time", "")
        if len(ts) >= 10:
            by_day[ts[:10]].append(entry)

    forecast = []
    for day_str in sorted(by_day.keys())[:7]:
        entries = by_day[day_str]
        temps = [
            _to_float(((e.get("data") or {}).get("instant") or {}).get("details", {}).get("air_temperature"))
            for e in entries
        ]
        temps = [t for t in temps if t is not None]
        rain_total = 0.0
        symbols = []
        for e in entries:
            d = e.get("data") or {}
            block = d.get("next_1_hours") or d.get("next_6_hours") or {}
            amt = _to_float((block.get("details") or {}).get("precipitation_amount"))
            if amt is not None:
                rain_total += amt
            sym = (block.get("summary") or {}).get("symbol_code")
            if sym:
                symbols.append(sym)
        mid_sym = symbols[len(symbols) // 2] if symbols else ""
        forecast.append({
            "date": day_str,
            "weather_code": _symbol_to_wmo_code(mid_sym),
            "temperature_max_c": round(max(temps), 1) if temps else None,
            "temperature_min_c": round(min(temps), 1) if temps else None,
            "rain_mm": round(rain_total, 1),
            "rain_probability_pct": None,
        })

    return {
        "location": {
            "name": place_name,
            "region": region,
            "country": country,
            "latitude": lat,
            "longitude": lon,
        },
        "current": {
            "time": first.get("time"),
            "temperature_c": inst.get("air_temperature"),
            "humidity_pct": inst.get("relative_humidity"),
            "precipitation_mm": first_rain if first_rain is not None else 0.0,
            "wind_kmh": round(wind_ms * 3.6, 1) if wind_ms is not None else None,
            "weather_code": _symbol_to_wmo_code(first_symbol),
        },
        "forecast": forecast,
        "source": "MET Norway",
        "timezone": "UTC",
        "disclaimer": "Model-based weather data from MET Norway, not a field measurement. Verify local conditions before irrigating.",
    }


def _wttr_to_wmo_code(desc):
    text = str(desc or "").lower()
    if "thunder" in text or "storm" in text:
        return 95
    if "snow" in text or "sleet" in text or "ice" in text:
        return 71
    if "rain" in text or "shower" in text:
        return 61
    if "drizzle" in text:
        return 51
    if "fog" in text or "mist" in text or "haze" in text:
        return 45
    if "cloud" in text or "overcast" in text:
        return 2
    return 0


def _fetch_wttr_fallback(city):
    data = _json(WTTR_URL.format(city=quote(city)))
    cur_list = data.get("current_condition") or []
    weather_days = data.get("weather") or []
    area_list = data.get("nearest_area") or []
    if not cur_list or not weather_days:
        raise WeatherUnavailable("Weather data is incomplete. Try again later.")

    cur = cur_list[0]
    area = area_list[0] if area_list else {}
    area_name = ((area.get("areaName") or [{}])[0]).get("value") or city
    region = ((area.get("region") or [{}])[0]).get("value") or ""
    country = ((area.get("country") or [{}])[0]).get("value") or ""

    forecast = []
    for day in weather_days[:7]:
        hourly = day.get("hourly") or []
        rain_mm = round(sum(_to_float(h.get("precipMM")) or 0.0 for h in hourly), 1)
        chances = [_to_float(h.get("chanceofrain")) for h in hourly if _to_float(h.get("chanceofrain")) is not None]
        rain_prob = int(round(max(chances))) if chances else None
        mid = hourly[len(hourly) // 2] if hourly else {}
        desc = ((mid.get("weatherDesc") or [{}])[0]).get("value", "")
        forecast.append({
            "date": day.get("date"),
            "weather_code": _wttr_to_wmo_code(desc),
            "temperature_max_c": _to_float(day.get("maxtempC")),
            "temperature_min_c": _to_float(day.get("mintempC")),
            "rain_mm": rain_mm,
            "rain_probability_pct": rain_prob,
        })

    cur_desc = ((cur.get("weatherDesc") or [{}])[0]).get("value", "")
    return {
        "location": {
            "name": area_name,
            "region": region,
            "country": country,
            "latitude": _to_float(area.get("latitude")),
            "longitude": _to_float(area.get("longitude")),
        },
        "current": {
            "time": cur.get("localObsDateTime"),
            "temperature_c": _to_float(cur.get("temp_C")),
            "humidity_pct": _to_float(cur.get("humidity")),
            "precipitation_mm": _to_float(cur.get("precipMM")),
            "wind_kmh": _to_float(cur.get("windspeedKmph")),
            "weather_code": _wttr_to_wmo_code(cur_desc),
        },
        "forecast": forecast,
        "source": "wttr.in",
        "timezone": "local",
        "disclaimer": "Model-based weather data, not a field measurement. Verify local conditions before irrigating.",
    }


def fetch_weather(city):
    city = city_name(city)
    cache_key = "agrivision-weather:" + city.casefold()
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    result = None
    for fetcher in (_fetch_open_meteo, _fetch_met_no, _fetch_wttr_fallback):
        try:
            result = fetcher(city)
            break
        except WeatherUnavailable:
            continue

    if result is None:
        raise WeatherUnavailable("Weather service is temporarily unavailable. Please retry.")

    cache.set(cache_key, result, timeout=600)
    return result


def irrigation_note(weather, moisture=None):
    days = weather.get("forecast", [])[:2]
    rain = [d.get("rain_mm") for d in days]
    chance = [d.get("rain_probability_pct") for d in days]
    meaningful_rain = any(isinstance(x, (int, float)) and x >= 5 for x in rain)
    likely_rain = any(isinstance(x, (int, float)) and x >= 70 for x in chance)
    if meaningful_rain or likely_rain:
        advice = "Rain is forecast in the next two days. Check field moisture and forecast updates before adding irrigation; ensure drainage."
    else:
        advice = "No substantial rain is indicated in the next two days. Check actual root-zone soil moisture before deciding whether irrigation is needed."
    if moisture is not None:
        try:
            level = float(moisture)
            if level < 25:
                advice += " Your entered moisture is low; confirm with an in-field measurement."
            elif level > 75:
                advice += " Your entered moisture is high; avoid watering until drainage and root-zone conditions are checked."
        except (ValueError, TypeError):
            pass
    return advice + " This is general guidance, not a litres-per-field prescription."