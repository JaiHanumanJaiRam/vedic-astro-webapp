"""
Vedic Astrology API — FastAPI backend
"""
import json
from datetime import datetime, date
from typing import Any

import pytz
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from geopy.geocoders import Nominatim
from pydantic import BaseModel
from timezonefinder import TimezoneFinder

from calculations import (
    datetime_to_jd, get_ayanamsa, calculate_ascendant,
    calculate_all_planets, build_chart,
    longitude_to_sign_degree, format_degree,
    SIGNS, SIGN_LORDS,
)
from chart_display import build_south_indian_chart
from dasa import (
    calculate_vimsottari_dasa, get_current_dasa,
    format_dasa_period, days_remaining,
    PLANET_COLORS, PLANET_SYMBOLS,
)
from predictions import (
    detect_yogas, get_dasa_prediction, get_lagna_analysis,
    analyse_houses, generate_life_summary,
    calculate_sahams, is_day_birth, SAHAM_WHAT_IS,
    HOUSE_SIGNIFICATIONS, PLANET_SIGNIFICATIONS,
    calculate_current_transits,
)

app = FastAPI(title="Vedic Astrology API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class BirthInput(BaseModel):
    name: str = ""
    birth_date: str   # "YYYY-MM-DD"
    birth_time: str   # "HH:MM"
    birth_place: str


def _serial(obj: Any) -> Any:
    """Recursively make any object JSON-safe."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, date):
        return obj.isoformat()
    if isinstance(obj, tuple):
        return [_serial(v) for v in obj]
    if isinstance(obj, list):
        return [_serial(v) for v in obj]
    if isinstance(obj, dict):
        return {str(k): _serial(v) for k, v in obj.items()}
    return obj


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/calculate")
def calculate(inp: BirthInput):
    # ── Geocode ──────────────────────────────────────────────
    geo = Nominatim(user_agent="vedic_astro_api_v1")
    loc = geo.geocode(inp.birth_place, timeout=10)
    if not loc:
        raise HTTPException(400, f"Location not found: {inp.birth_place}")

    lat, lon = loc.latitude, loc.longitude
    address = loc.address

    tz_str = TimezoneFinder().timezone_at(lat=lat, lng=lon) or "UTC"
    tz = pytz.timezone(tz_str)

    birth_date = datetime.strptime(inp.birth_date, "%Y-%m-%d").date()
    birth_time_obj = datetime.strptime(inp.birth_time, "%H:%M").time()
    local_dt = datetime.combine(birth_date, birth_time_obj)
    utc_dt = tz.localize(local_dt).astimezone(pytz.utc).replace(tzinfo=None)

    # ── Calculations ─────────────────────────────────────────
    jd       = datetime_to_jd(utc_dt)
    ayanamsa = get_ayanamsa(jd)
    asc_lon  = calculate_ascendant(jd, lat, lon, ayanamsa)
    asc_sign, asc_deg, _ = longitude_to_sign_degree(asc_lon)

    positions = calculate_all_planets(jd, ayanamsa)
    chart     = build_chart(positions, asc_lon)

    moon_lon = chart["Moon"]["longitude"]
    dasas    = calculate_vimsottari_dasa(local_dt, moon_lon)
    current_maha, current_antar, current_pratyantar = get_current_dasa(dasas)

    yogas          = detect_yogas(chart, asc_sign)
    lagna_analysis = get_lagna_analysis(asc_sign, chart)
    house_analysis = analyse_houses(chart, asc_sign)
    life_summary   = generate_life_summary(chart, asc_sign, yogas, current_maha)
    dasa_pred      = (get_dasa_prediction(current_maha["planet"], current_antar["planet"],
                                          chart, asc_sign)
                      if current_maha and current_antar else None)

    day_birth    = is_day_birth(chart)
    sahams       = calculate_sahams(chart, asc_sign, day_birth)
    transit_data = calculate_current_transits(chart, asc_sign, local_dt)

    # ── Plotly chart figure ───────────────────────────────────
    fig = build_south_indian_chart(chart, f"D1 · {asc_sign} Lagna")
    chart_figure = json.loads(fig.to_json())

    # ── Add display helpers to dasas ─────────────────────────
    today = datetime.now()
    for dasa in dasas:
        dasa["duration_str"]  = format_dasa_period(dasa["years"])
        dasa["remaining_str"] = days_remaining(dasa["end"])
        dasa["is_past"]       = dasa["end"] < today
        for antar in dasa.get("antardasas", []):
            antar["duration_str"]  = format_dasa_period(antar["years"])
            antar["remaining_str"] = days_remaining(antar["end"])
            for prat in antar.get("pratyantar", []):
                prat["duration_str"] = format_dasa_period(prat["years"])

    result = {
        "name":           inp.name,
        "birth_date":     inp.birth_date,
        "birth_time":     inp.birth_time,
        "address":        address,
        "tz_str":         tz_str,
        "ayanamsa":       ayanamsa,
        "asc_sign":       asc_sign,
        "asc_deg":        asc_deg,
        "asc_deg_fmt":    format_degree(asc_deg),
        "day_birth":      day_birth,
        "chart":          chart,
        "chart_figure":   chart_figure,
        "dasas":          dasas,
        "current_maha":   current_maha,
        "current_antar":  current_antar,
        "current_pratyantar": current_pratyantar,
        "yogas":          yogas,
        "lagna_analysis": lagna_analysis,
        "house_analysis": house_analysis,
        "life_summary":   life_summary,
        "dasa_pred":      dasa_pred,
        "sahams":         sahams,
        "transit_data":   {
            "analysis":   transit_data["analysis"],
            "query_date": transit_data["query_date"].isoformat(),
        },
        "planet_symbols":       PLANET_SYMBOLS,
        "planet_colors":        PLANET_COLORS,
        "house_significations": {str(k): list(v) for k, v in HOUSE_SIGNIFICATIONS.items()},
        "planet_significations": PLANET_SIGNIFICATIONS,
        "saham_what_is":        SAHAM_WHAT_IS,
    }

    return JSONResponse(content=_serial(result))
