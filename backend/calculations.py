"""
Vedic Astrology Astronomical Calculations
Uses Swiss Ephemeris (pyswisseph) with Lahiri ayanamsa for sidereal positions.
"""

import swisseph as swe
from datetime import datetime, timezone
import math

# --- Constants ---

PLANETS = {
    'Sun':     swe.SUN,
    'Moon':    swe.MOON,
    'Mars':    swe.MARS,
    'Mercury': swe.MERCURY,
    'Jupiter': swe.JUPITER,
    'Venus':   swe.VENUS,
    'Saturn':  swe.SATURN,
    'Rahu':    swe.MEAN_NODE,   # North Node
}

SIGNS = [
    'Aries', 'Taurus', 'Gemini', 'Cancer',
    'Leo', 'Virgo', 'Libra', 'Scorpio',
    'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
]

SIGN_LORDS = {
    'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
    'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
    'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
    'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
}

NAKSHATRAS = [
    ('Ashwini', 'Ketu'),     ('Bharani', 'Venus'),    ('Krittika', 'Sun'),
    ('Rohini', 'Moon'),      ('Mrigashira', 'Mars'),  ('Ardra', 'Rahu'),
    ('Punarvasu', 'Jupiter'),('Pushya', 'Saturn'),    ('Ashlesha', 'Mercury'),
    ('Magha', 'Ketu'),       ('Purva Phalguni', 'Venus'), ('Uttara Phalguni', 'Sun'),
    ('Hasta', 'Moon'),       ('Chitra', 'Mars'),      ('Swati', 'Rahu'),
    ('Vishakha', 'Jupiter'), ('Anuradha', 'Saturn'),  ('Jyeshtha', 'Mercury'),
    ('Mula', 'Ketu'),        ('Purva Ashadha', 'Venus'), ('Uttara Ashadha', 'Sun'),
    ('Shravana', 'Moon'),    ('Dhanishtha', 'Mars'),  ('Shatabhisha', 'Rahu'),
    ('Purva Bhadrapada', 'Jupiter'), ('Uttara Bhadrapada', 'Saturn'), ('Revati', 'Mercury'),
]

# Nakshatra span = 360/27 = 13°20'
NAKSHATRA_SPAN = 360 / 27  # 13.3333...

EXALTATION = {
    'Sun': 'Aries', 'Moon': 'Taurus', 'Mars': 'Capricorn',
    'Mercury': 'Virgo', 'Jupiter': 'Cancer', 'Venus': 'Pisces',
    'Saturn': 'Libra', 'Rahu': 'Gemini', 'Ketu': 'Sagittarius'
}

DEBILITATION = {
    'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
    'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
    'Saturn': 'Aries', 'Rahu': 'Sagittarius', 'Ketu': 'Gemini'
}

OWN_SIGNS = {
    'Sun': ['Leo'],
    'Moon': ['Cancer'],
    'Mars': ['Aries', 'Scorpio'],
    'Mercury': ['Gemini', 'Virgo'],
    'Jupiter': ['Sagittarius', 'Pisces'],
    'Venus': ['Taurus', 'Libra'],
    'Saturn': ['Capricorn', 'Aquarius'],
    'Rahu': [],
    'Ketu': [],
}

SIGN_NATURE = {
    'Aries': 'Movable', 'Taurus': 'Fixed', 'Gemini': 'Dual',
    'Cancer': 'Movable', 'Leo': 'Fixed', 'Virgo': 'Dual',
    'Libra': 'Movable', 'Scorpio': 'Fixed', 'Sagittarius': 'Dual',
    'Capricorn': 'Movable', 'Aquarius': 'Fixed', 'Pisces': 'Dual'
}

SIGN_ELEMENT = {
    'Aries': 'Fire', 'Taurus': 'Earth', 'Gemini': 'Air',
    'Cancer': 'Water', 'Leo': 'Fire', 'Virgo': 'Earth',
    'Libra': 'Air', 'Scorpio': 'Water', 'Sagittarius': 'Fire',
    'Capricorn': 'Earth', 'Aquarius': 'Air', 'Pisces': 'Water'
}

NATURAL_BENEFICS = ['Jupiter', 'Venus', 'Mercury', 'Moon']
NATURAL_MALEFICS = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']


def datetime_to_jd(dt: datetime) -> float:
    """Convert a UTC datetime to Julian Day Number."""
    return swe.julday(dt.year, dt.month, dt.day,
                      dt.hour + dt.minute / 60.0 + dt.second / 3600.0)


def get_ayanamsa(jd: float) -> float:
    """Return Lahiri ayanamsa for given Julian Day."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.get_ayanamsa(jd)


def tropical_to_sidereal(tropical_lon: float, ayanamsa: float) -> float:
    """Convert tropical longitude to sidereal."""
    sid = tropical_lon - ayanamsa
    return sid % 360


def longitude_to_sign_degree(lon: float):
    """Return (sign_name, degree_in_sign, sign_index)."""
    sign_index = int(lon / 30)
    degree_in_sign = lon % 30
    return SIGNS[sign_index], degree_in_sign, sign_index


def longitude_to_nakshatra(lon: float):
    """Return (nakshatra_name, nakshatra_lord, pada, degree_in_nakshatra)."""
    nak_index = int(lon / NAKSHATRA_SPAN)
    nak_index = min(nak_index, 26)
    degree_in_nak = lon % NAKSHATRA_SPAN
    pada = int(degree_in_nak / (NAKSHATRA_SPAN / 4)) + 1
    nak_name, nak_lord = NAKSHATRAS[nak_index]
    return nak_name, nak_lord, pada, degree_in_nak


def calculate_ascendant(jd: float, lat: float, lon: float, ayanamsa: float) -> float:
    """Calculate sidereal ascendant longitude."""
    houses, ascmc = swe.houses(jd, lat, lon, b'P')  # Placidus
    asc_tropical = ascmc[0]
    return tropical_to_sidereal(asc_tropical, ayanamsa)


def calculate_all_planets(jd: float, ayanamsa: float) -> dict:
    """
    Calculate sidereal longitudes for all planets + Ketu.
    Returns dict: planet_name -> longitude (0-360).
    """
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    positions = {}
    for name, planet_id in PLANETS.items():
        result, _ = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
        lon = result[0] % 360
        speed = result[3]  # degrees/day
        positions[name] = {'longitude': lon, 'speed': speed, 'retrograde': speed < 0}

    # Ketu is always opposite Rahu
    rahu_lon = positions['Rahu']['longitude']
    ketu_lon = (rahu_lon + 180) % 360
    positions['Ketu'] = {'longitude': ketu_lon, 'speed': positions['Rahu']['speed'], 'retrograde': False}

    return positions


def build_chart(positions: dict, asc_lon: float) -> dict:
    """
    Build full chart data: add sign, house, nakshatra for each planet.
    """
    asc_sign_idx = int(asc_lon / 30)

    chart = {}
    for planet, data in positions.items():
        lon = data['longitude']
        sign, degree, sign_idx = longitude_to_sign_degree(lon)
        nak_name, nak_lord, pada, deg_in_nak = longitude_to_nakshatra(lon)

        # House = how many signs from ascendant sign
        house = ((sign_idx - asc_sign_idx) % 12) + 1

        strength = get_planet_strength(planet, sign)

        chart[planet] = {
            'longitude': lon,
            'sign': sign,
            'sign_index': sign_idx,
            'degree': degree,
            'house': house,
            'nakshatra': nak_name,
            'nakshatra_lord': nak_lord,
            'pada': pada,
            'retrograde': data['retrograde'],
            'strength': strength,
        }

    # Add ascendant
    asc_sign, asc_deg, asc_sign_idx = longitude_to_sign_degree(asc_lon)
    asc_nak, asc_nak_lord, asc_pada, _ = longitude_to_nakshatra(asc_lon)
    chart['Ascendant'] = {
        'longitude': asc_lon,
        'sign': asc_sign,
        'sign_index': asc_sign_idx,
        'degree': asc_deg,
        'house': 1,
        'nakshatra': asc_nak,
        'nakshatra_lord': asc_nak_lord,
        'pada': asc_pada,
        'retrograde': False,
        'strength': 'Neutral',
    }

    return chart


def get_planet_strength(planet: str, sign: str) -> str:
    """Return dignified status of planet in sign."""
    if planet == 'Ascendant':
        return 'Neutral'
    if EXALTATION.get(planet) == sign:
        return 'Exalted'
    if DEBILITATION.get(planet) == sign:
        return 'Debilitated'
    if sign in OWN_SIGNS.get(planet, []):
        return 'Own Sign'
    # Moolatrikona check (simplified)
    MOOLATRIKONA = {
        'Sun': 'Leo', 'Moon': 'Taurus', 'Mars': 'Aries',
        'Mercury': 'Virgo', 'Jupiter': 'Sagittarius',
        'Venus': 'Libra', 'Saturn': 'Aquarius'
    }
    if MOOLATRIKONA.get(planet) == sign:
        return 'Moolatrikona'
    return 'Neutral'


def get_lagna_lord(asc_sign: str) -> str:
    return SIGN_LORDS[asc_sign]


def houses_with_occupants(chart: dict) -> dict:
    """Return dict of house number -> list of planets in that house."""
    houses = {i: [] for i in range(1, 13)}
    for planet, data in chart.items():
        if planet == 'Ascendant':
            continue
        houses[data['house']].append(planet)
    return houses


def get_house_sign(asc_sign_idx: int, house: int) -> str:
    """Return the sign that falls in a given house number."""
    return SIGNS[(asc_sign_idx + house - 1) % 12]


def format_degree(lon: float) -> str:
    """Format longitude as degrees, minutes, seconds."""
    d = int(lon)
    m = int((lon - d) * 60)
    s = int(((lon - d) * 60 - m) * 60)
    return f"{d}° {m}' {s}\""


def get_planet_in_house(chart: dict, house: int) -> list:
    """Get list of planets in a given house."""
    return [p for p, d in chart.items() if d.get('house') == house and p != 'Ascendant']
