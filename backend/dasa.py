"""
Vimsottari Dasa Engine
Based on: Crux of Vedic Astrology - Timing of Events by Sanjay Rath

The Vimsottari dasa is a 120-year system initiated from the Moon's nakshatra.
Each nakshatra is ruled by a planet with a fixed dasa period.
"""

from datetime import datetime, timedelta
from calculations import NAKSHATRAS, NAKSHATRA_SPAN

# Vimsottari dasa periods in years
DASA_YEARS = {
    'Ketu':    7,
    'Venus':   20,
    'Sun':     6,
    'Moon':    10,
    'Mars':    7,
    'Rahu':    18,
    'Jupiter': 16,
    'Saturn':  19,
    'Mercury': 17,
}

# Order of dasas
DASA_ORDER = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']

TOTAL_YEARS = 120  # Sum of all dasa years

# Planet colors — Japanese zen palette
# Sun: warm sumi gold · Moon: misty silver · Mars: torii vermilion
# Mercury: celadon jade · Jupiter: imperial amber · Venus: sakura blush
# Saturn: charcoal sumi · Rahu: indigo ink · Ketu: wisteria
PLANET_COLORS = {
    'Sun':     '#9A6A18',   # Deep sumi gold
    'Moon':    '#3A6A8A',   # Deep indigo-blue
    'Mars':    '#8B2121',   # Torii vermilion
    'Mercury': '#2A6A4A',   # Deep celadon jade
    'Jupiter': '#7A5A10',   # Deep amber
    'Venus':   '#8A3A5A',   # Deep sakura
    'Saturn':  '#4A4A5A',   # Charcoal
    'Rahu':    '#2A4A6A',   # Deep indigo
    'Ketu':    '#5A3A6A',   # Deep wisteria
}

PLANET_SYMBOLS = {
    'Sun': '☉', 'Moon': '☽', 'Mars': '♂', 'Mercury': '☿',
    'Jupiter': '♃', 'Venus': '♀', 'Saturn': '♄',
    'Rahu': '☊', 'Ketu': '☋'
}


def get_moon_nakshatra_and_balance(moon_lon: float):
    """
    Given Moon's sidereal longitude, return:
    - nakshatra index (0-26)
    - nakshatra lord (dasa planet)
    - fraction of nakshatra elapsed
    - balance fraction (remaining)
    """
    nak_idx = int(moon_lon / NAKSHATRA_SPAN)
    nak_idx = min(nak_idx, 26)
    deg_in_nak = moon_lon % NAKSHATRA_SPAN
    elapsed_fraction = deg_in_nak / NAKSHATRA_SPAN
    balance_fraction = 1.0 - elapsed_fraction
    _, nak_lord = NAKSHATRAS[nak_idx]
    return nak_idx, nak_lord, elapsed_fraction, balance_fraction


def years_to_timedelta(years: float) -> timedelta:
    """Convert decimal years to timedelta (using 365.25 days/year)."""
    return timedelta(days=years * 365.25)


def calculate_vimsottari_dasa(birth_dt: datetime, moon_lon: float):
    """
    Calculate Vimsottari Mahadasa periods from birth.

    Returns a list of dicts:
    {
        'planet': str,
        'start': datetime,
        'end': datetime,
        'years': float,
        'antardasas': [...]
    }
    """
    nak_idx, nak_lord, elapsed_frac, balance_frac = get_moon_nakshatra_and_balance(moon_lon)

    # Find position of nak_lord in DASA_ORDER
    dasa_start_idx = DASA_ORDER.index(nak_lord)

    dasas = []
    current_date = birth_dt

    # First dasa: partial (balance)
    first_planet = DASA_ORDER[dasa_start_idx]
    first_years = DASA_YEARS[first_planet] * balance_frac
    first_end = current_date + years_to_timedelta(first_years)

    dasas.append({
        'planet': first_planet,
        'start': current_date,
        'end': first_end,
        'years': first_years,
        'antardasas': calculate_antardasas(first_planet, current_date, first_years),
        'partial': True,
        'balance_years': first_years,
    })
    current_date = first_end

    # Remaining dasas (full cycles)
    for i in range(1, 9):
        planet = DASA_ORDER[(dasa_start_idx + i) % 9]
        years = DASA_YEARS[planet]
        end_date = current_date + years_to_timedelta(years)

        dasas.append({
            'planet': planet,
            'start': current_date,
            'end': end_date,
            'years': years,
            'antardasas': calculate_antardasas(planet, current_date, years),
            'partial': False,
        })
        current_date = end_date

    return dasas


def calculate_antardasas(maha_planet: str, maha_start: datetime, maha_years: float):
    """
    Calculate Antardasa (sub-periods) within a Mahadasa.
    Antardasa of planet X within Mahadasa of planet Y =
    (DASA_YEARS[Y] * DASA_YEARS[X]) / 120 years
    """
    maha_start_idx = DASA_ORDER.index(maha_planet)
    antardasas = []
    current_date = maha_start

    for i in range(9):
        antar_planet = DASA_ORDER[(maha_start_idx + i) % 9]
        # Proportional: (maha_years * antar_planet_years) / 120
        # But if maha is partial, scale proportionally
        full_maha_years = DASA_YEARS[maha_planet]
        antar_years = (full_maha_years * DASA_YEARS[antar_planet] / TOTAL_YEARS)
        # Scale if partial
        antar_years_scaled = antar_years * (maha_years / full_maha_years)
        end_date = current_date + years_to_timedelta(antar_years_scaled)

        antardasas.append({
            'planet': antar_planet,
            'start': current_date,
            'end': end_date,
            'years': antar_years_scaled,
            'pratyantar': calculate_pratyantar(antar_planet, maha_planet, current_date, antar_years_scaled, maha_years),
        })
        current_date = end_date

    return antardasas


def calculate_pratyantar(antar_planet: str, maha_planet: str,
                          antar_start: datetime, antar_years: float, maha_years: float):
    """
    Calculate Pratyantar dasa (sub-sub-periods) within an Antardasa.
    """
    antar_start_idx = DASA_ORDER.index(antar_planet)
    pratyantars = []
    current_date = antar_start
    full_maha_years = DASA_YEARS[maha_planet]
    full_antar_years = DASA_YEARS[antar_planet] * full_maha_years / TOTAL_YEARS

    for i in range(9):
        pratyantar_planet = DASA_ORDER[(antar_start_idx + i) % 9]
        pratyantar_years = (full_antar_years * DASA_YEARS[pratyantar_planet] / TOTAL_YEARS)
        # Scale
        pratyantar_years_scaled = pratyantar_years * (antar_years / full_antar_years) if full_antar_years > 0 else 0
        end_date = current_date + years_to_timedelta(pratyantar_years_scaled)

        pratyantars.append({
            'planet': pratyantar_planet,
            'start': current_date,
            'end': end_date,
            'years': pratyantar_years_scaled,
        })
        current_date = end_date

    return pratyantars


def get_current_dasa(dasas: list, query_date: datetime = None):
    """Find current Mahadasa, Antardasa, Pratyantar for a given date."""
    if query_date is None:
        query_date = datetime.now()

    current_maha = None
    current_antar = None
    current_pratyantar = None

    for dasa in dasas:
        if dasa['start'] <= query_date < dasa['end']:
            current_maha = dasa
            for antar in dasa['antardasas']:
                if antar['start'] <= query_date < antar['end']:
                    current_antar = antar
                    for pratyantar in antar.get('pratyantar', []):
                        if pratyantar['start'] <= query_date < pratyantar['end']:
                            current_pratyantar = pratyantar
                            break
                    break
            break

    return current_maha, current_antar, current_pratyantar


def format_dasa_period(years: float) -> str:
    """Format dasa period as years-months-days."""
    total_days = int(years * 365.25)
    y = total_days // 365
    remaining = total_days % 365
    m = remaining // 30
    d = remaining % 30
    parts = []
    if y: parts.append(f"{y}y")
    if m: parts.append(f"{m}m")
    if d: parts.append(f"{d}d")
    return ' '.join(parts) if parts else '0d'


def days_remaining(end_date: datetime, query_date: datetime = None) -> str:
    """Return human-readable time remaining until end_date."""
    if query_date is None:
        query_date = datetime.now()
    delta = end_date - query_date
    if delta.days < 0:
        return "Completed"
    years = delta.days / 365.25
    months = (delta.days % 365) / 30
    days = delta.days % 30
    parts = []
    if int(years): parts.append(f"{int(years)}y")
    if int(months): parts.append(f"{int(months)}m")
    parts.append(f"{int(days)}d")
    return ' '.join(parts)
