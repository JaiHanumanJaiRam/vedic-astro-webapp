"""
South Indian Birth Chart Visualizer — Japanese Zen Edition
Renders a traditional South Indian Kundali with wabi-sabi ink aesthetics.
"""

import plotly.graph_objects as go
from calculations import SIGNS, SIGN_LORDS

# South Indian layout: fixed sign positions in a 4x4 grid
SI_GRID_SIGNS = [
    [11, 0, 1, 2],
    [10, -1, -1, 3],
    [9,  -1, -1, 4],
    [8,  7,  6,  5],
]

PLANET_ABBREV = {
    'Sun': 'Su', 'Moon': 'Mo', 'Mars': 'Ma', 'Mercury': 'Me',
    'Jupiter': 'Ju', 'Venus': 'Ve', 'Saturn': 'Sa', 'Rahu': 'Ra',
    'Ketu': 'Ke', 'Ascendant': 'Lg'
}

# Zen palette — ink, stone, earth tones
PLANET_COLOR_MAP = {
    'Sun':       '#9A6A18',  # Deep sumi gold (visible on light bg)
    'Moon':      '#3A6A8A',  # Deep indigo-blue
    'Mars':      '#8B2121',  # Torii vermilion
    'Mercury':   '#2A6A4A',  # Deep celadon jade
    'Jupiter':   '#7A5A10',  # Deep amber
    'Venus':     '#8A3A5A',  # Deep sakura
    'Saturn':    '#4A4A5A',  # Charcoal
    'Rahu':      '#2A4A6A',  # Deep indigo
    'Ketu':      '#5A3A6A',  # Deep wisteria
    'Ascendant': '#8B2121',  # Torii red
}

# Light washi zen colors
INK       = '#F5F0E8'       # Washi paper background
PAPER     = '#FBF8F2'       # Lighter washi for cells
BORDER    = '#C8C0B0'       # Aged ink border
SIGN_TEXT = '#9A8A78'       # Stone gray for sign labels
NUM_TEXT  = '#C0B0A0'       # Very muted number


def build_south_indian_chart(chart: dict, title: str = "Janma Kundali") -> go.Figure:
    """Build a South Indian birth chart with Japanese zen ink aesthetics."""
    fig = go.Figure()

    cell_size = 2.0
    grid_w = 4 * cell_size
    grid_h = 4 * cell_size

    # ── Draw outer border (torii-inspired frame)
    fig.add_shape(
        type='rect', x0=-0.04, y0=-0.04, x1=grid_w + 0.04, y1=grid_h + 0.04,
        line=dict(color='#8B2121', width=2.5),
        fillcolor='rgba(0,0,0,0)',
    )
    fig.add_shape(
        type='rect', x0=-0.12, y0=-0.12, x1=grid_w + 0.12, y1=grid_h + 0.12,
        line=dict(color='#D0C0B0', width=1),
        fillcolor='rgba(0,0,0,0)',
    )

    # ── Draw cells
    for row in range(4):
        for col in range(4):
            sign_idx = SI_GRID_SIGNS[row][col]
            if sign_idx == -1:
                continue

            x0 = col * cell_size
            y0 = (3 - row) * cell_size
            x1 = x0 + cell_size
            y1 = y0 + cell_size
            sign_name = SIGNS[sign_idx]

            # Alternating subtle cell tones like aged tatami / washi
            shade = '#FBF8F2' if (row + col) % 2 == 0 else '#F5F0E8'
            fig.add_shape(
                type='rect',
                x0=x0, y0=y0, x1=x1, y1=y1,
                line=dict(color=BORDER, width=1),
                fillcolor=shade,
            )

            # Tiny corner triangle accent (top-right) — ink brushstroke feel
            fig.add_shape(
                type='line',
                x0=x1 - 0.18, y0=y1,
                x1=x1, y1=y1 - 0.18,
                line=dict(color='#4A3828', width=1),
            )

            # Sign abbreviation — top-left, muted stone ink
            fig.add_annotation(
                x=x0 + 0.09, y=y1 - 0.09,
                text=sign_name[:3].upper(),
                showarrow=False,
                font=dict(size=7, color=SIGN_TEXT, family='Georgia, serif'),
                xanchor='left', yanchor='top',
            )

            # Sign number — top-right, very faint
            fig.add_annotation(
                x=x1 - 0.09, y=y1 - 0.09,
                text=str(sign_idx + 1),
                showarrow=False,
                font=dict(size=7, color=NUM_TEXT, family='Georgia, serif'),
                xanchor='right', yanchor='top',
            )

    # ── Central panel
    cx0, cy0 = cell_size, cell_size
    cx1, cy1 = 3 * cell_size, 3 * cell_size

    fig.add_shape(
        type='rect', x0=cx0, y0=cy0, x1=cx1, y1=cy1,
        line=dict(color='#C8B8A8', width=1.5),
        fillcolor='#F5F0E8',
    )
    margin = 0.1
    fig.add_shape(
        type='rect',
        x0=cx0 + margin, y0=cy0 + margin,
        x1=cx1 - margin, y1=cy1 - margin,
        line=dict(color='#E0D8C8', width=1),
        fillcolor='rgba(0,0,0,0)',
    )

    # Diagonal cross lines (subtle)
    fig.add_shape(type='line',
        x0=cx0, y0=cy0, x1=cx1, y1=cy1,
        line=dict(color='#E0D8C8', width=0.8))
    fig.add_shape(type='line',
        x0=cx0, y0=cy1, x1=cx1, y1=cy0,
        line=dict(color='#E0D8C8', width=0.8))

    # Center text
    center_x = (cx0 + cx1) / 2
    center_y = (cy0 + cy1) / 2
    fig.add_annotation(
        x=center_x, y=center_y + 0.18,
        text="<b>命 盤</b>",
        showarrow=False,
        font=dict(size=18, color='#8B2121', family='Georgia, serif'),
        xanchor='center', yanchor='middle',
    )
    fig.add_annotation(
        x=center_x, y=center_y - 0.18,
        text=title,
        showarrow=False,
        font=dict(size=8, color='#9A8A78', family='Georgia, serif'),
        xanchor='center', yanchor='middle',
    )

    # ── Place planets
    sign_planets = {i: [] for i in range(12)}
    for planet, data in chart.items():
        sign_planets[data['sign_index']].append((planet, data))

    for row in range(4):
        for col in range(4):
            sign_idx = SI_GRID_SIGNS[row][col]
            if sign_idx == -1:
                continue

            planets_here = sign_planets[sign_idx]
            if not planets_here:
                continue

            x0 = col * cell_size
            y0 = (3 - row) * cell_size
            x1 = x0 + cell_size
            y1 = y0 + cell_size

            padding_top = 0.38
            line_height  = 0.24
            chars_per_line = 3
            lines, current_line = [], []

            for planet, data in planets_here:
                abbrev = PLANET_ABBREV.get(planet, planet[:2])
                if data.get('retrograde') and planet not in ('Rahu', 'Ketu', 'Ascendant'):
                    abbrev += '℞'
                current_line.append((planet, abbrev))
                if len(current_line) == chars_per_line:
                    lines.append(current_line)
                    current_line = []
            if current_line:
                lines.append(current_line)

            for line_idx, line in enumerate(lines):
                y_pos = y1 - padding_top - line_idx * line_height
                spacing = (x1 - x0 - 0.15) / max(len(line), 1)

                for char_idx, (planet, abbrev) in enumerate(line):
                    x_pos = x0 + 0.08 + char_idx * spacing + spacing * 0.5
                    color = PLANET_COLOR_MAP.get(planet, '#A09080')
                    is_asc = planet == 'Ascendant'

                    fig.add_annotation(
                        x=x_pos, y=y_pos,
                        text=f"<b>{abbrev}</b>",
                        showarrow=False,
                        font=dict(
                            size=10 if is_asc else 11,
                            color=color,
                            family='Georgia, serif',
                        ),
                        xanchor='center', yanchor='top',
                    )

    # ── Layout
    fig.update_layout(
        width=520, height=520,
        paper_bgcolor='#F5F0E8',
        plot_bgcolor='#F5F0E8',
        showlegend=False,
        margin=dict(l=20, r=20, t=36, b=20),
        title=dict(
            text='',   # Title rendered inside chart
            font=dict(color='#8A7060', size=13, family='Georgia, serif'),
            x=0.5,
        ),
        xaxis=dict(
            range=[-0.2, grid_w + 0.2], showgrid=False, zeroline=False,
            showticklabels=False, fixedrange=True,
        ),
        yaxis=dict(
            range=[-0.2, grid_h + 0.2], showgrid=False, zeroline=False,
            showticklabels=False, fixedrange=True, scaleanchor='x',
        ),
    )

    return fig
