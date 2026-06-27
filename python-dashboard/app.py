# -*- coding: utf-8 -*-
"""
app.py -- Dashboard de telemetria de vuelo en vivo.
Corre con:  python app.py
Abre en:    http://localhost:8050
"""
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go

from receiver import TelemetryReceiver

# -- Iniciar receptor UDP
receiver = TelemetryReceiver(host="0.0.0.0", port=5005)
receiver.start()

# -- Colores
BG         = "#0d1117"
SURFACE    = "#161b22"
SURFACE2   = "#21262d"
BORDER     = "#30363d"
TEXT       = "#e6edf3"
TEXT_MUTED = "#8b949e"
ACCENT     = "#58a6ff"
GREEN      = "#3fb950"
ORANGE     = "#d29922"
RED        = "#f85149"
PURPLE     = "#bc8cff"
YELLOW     = "#e3b341"

PHASE_COLORS = {
    "GROUND":     TEXT_MUTED,
    "TAKEOFF":    YELLOW,
    "CLIMB":      GREEN,
    "CRUISE":     ACCENT,
    "TURBULENCE": RED,
    "DESCENT":    ORANGE,
    "LANDING":    PURPLE,
}

# -- UI helpers
def kpi_card(title, value_id, unit, color=TEXT):
    return html.Div([
        html.P(title, style={
            "color": TEXT_MUTED, "fontSize": "11px",
            "margin": "0 0 4px", "textTransform": "uppercase",
            "letterSpacing": "0.08em", "fontFamily": "monospace"
        }),
        html.Div([
            html.Span(id=value_id, style={
                "fontSize": "28px", "fontWeight": "700",
                "color": color, "fontFamily": "monospace"
            }),
            html.Span(" " + unit, style={
                "fontSize": "13px", "color": TEXT_MUTED,
                "fontFamily": "monospace"
            }),
        ]),
    ], style={
        "background": SURFACE2, "border": "1px solid " + BORDER,
        "borderRadius": "8px", "padding": "16px 20px",
        "flex": "1", "minWidth": "120px",
    })


# -- Layout
app = dash.Dash(__name__, title="Flight Telemetry")



app.layout = html.Div(style={
    "backgroundColor": BG, "minHeight": "100vh",
    "fontFamily": "Inter, Segoe UI, sans-serif", "color": TEXT,
}, children=[

    # Header
    html.Div([
        html.Div([
            html.Span(">> ", style={"color": ACCENT, "fontSize": "20px",
                                          "fontFamily": "monospace", "marginRight": "6px"}),
            html.Span("FLIGHT TELEMETRY", style={
                "fontFamily": "monospace", "fontWeight": "700",
                "fontSize": "16px", "letterSpacing": "0.1em",
            }),
            html.Span(" | AVYONIX DEMO", style={
                "fontFamily": "monospace", "fontSize": "13px",
                "color": TEXT_MUTED, "marginLeft": "6px"
            }),
        ], style={"display": "flex", "alignItems": "center"}),
        html.Div([
            html.Span("PHASE: ", style={
                "color": TEXT_MUTED, "fontSize": "12px", "fontFamily": "monospace"
            }),
            html.Span(id="phase-badge", style={
                "fontFamily": "monospace", "fontWeight": "700",
                "fontSize": "13px", "padding": "2px 10px",
                "borderRadius": "4px", "background": SURFACE2,
                "border": "1px solid " + BORDER,
            }),
            html.Span(id="packet-count", style={
                "fontFamily": "monospace", "fontSize": "11px",
                "color": TEXT_MUTED, "marginLeft": "16px"
            }),
        ], style={"display": "flex", "alignItems": "center"}),
    ], style={
        "display": "flex", "justifyContent": "space-between",
        "alignItems": "center", "padding": "14px 28px",
        "background": SURFACE, "borderBottom": "1px solid " + BORDER,
    }),

    # KPIs
    html.Div([
        kpi_card("Altitud",       "kpi-alt",  "m",    ACCENT),
        kpi_card("Velocidad",     "kpi-spd",  "km/h", GREEN),
        kpi_card("Temperatura",   "kpi-tmp",  "C",    YELLOW),
        kpi_card("Vel. Vertical", "kpi-vs",   "m/s",  ORANGE),
        kpi_card("Combustible",   "kpi-fuel", "%",    PURPLE),
    ], style={"display": "flex", "gap": "12px", "padding": "16px 28px", "flexWrap": "wrap"}),

    # Alertas
    html.Div([
        html.Div(id="alert-fuel", style={"display": "none"}),
        html.Div(id="alert-tmp",  style={"display": "none"}),
        html.Div(id="alert-vs",   style={"display": "none"}),
    ], style={"padding": "0 28px 12px", "display": "flex", "flexWrap": "wrap", "gap": "8px"}),

    # Graficas fila 1
    html.Div([
        html.Div([
            dcc.Graph(id="chart-alt-spd", style={"height": "280px"},
                      config={"displayModeBar": False}),
        ], style={"flex": "2", "minWidth": "300px",
                  "background": SURFACE, "border": "1px solid " + BORDER,
                  "borderRadius": "8px", "overflow": "hidden"}),
        html.Div([
            dcc.Graph(id="chart-attitude", style={"height": "280px"},
                      config={"displayModeBar": False}),
        ], style={"flex": "1", "minWidth": "260px",
                  "background": SURFACE, "border": "1px solid " + BORDER,
                  "borderRadius": "8px", "overflow": "hidden"}),
    ], style={"display": "flex", "gap": "12px", "padding": "0 28px 12px", "flexWrap": "wrap"}),

    # Graficas fila 2
    html.Div([
        html.Div([
            dcc.Graph(id="chart-temp-fuel", style={"height": "220px"},
                      config={"displayModeBar": False}),
        ], style={"flex": "1", "minWidth": "300px",
                  "background": SURFACE, "border": "1px solid " + BORDER,
                  "borderRadius": "8px", "overflow": "hidden"}),
        html.Div([
            html.P("RAW DATA", style={
                "fontFamily": "monospace", "fontSize": "11px",
                "color": TEXT_MUTED, "textTransform": "uppercase",
                "letterSpacing": "0.08em", "padding": "12px 16px 4px", "margin": "0"
            }),
            html.Pre(id="raw-data", style={
                "fontFamily": "monospace", "fontSize": "11px",
                "color": GREEN, "padding": "0 16px 12px",
                "margin": "0", "overflowX": "auto",
            }),
        ], style={"flex": "1", "minWidth": "240px",
                  "background": SURFACE, "border": "1px solid " + BORDER,
                  "borderRadius": "8px", "overflow": "hidden"}),
    ], style={"display": "flex", "gap": "12px", "padding": "0 28px 28px", "flexWrap": "wrap"}),

    dcc.Interval(id="interval", interval=150, n_intervals=0),
])


# -- Chart base layout
def dark_layout(**kwargs):
    base = dict(
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font_color=TEXT, font_family="monospace",
        xaxis=dict(showgrid=True, gridcolor=BORDER, zeroline=False,
                   tickfont=dict(size=10), color=TEXT_MUTED),
        yaxis=dict(showgrid=True, gridcolor=BORDER, zeroline=False,
                   tickfont=dict(size=10), color=TEXT_MUTED),
        margin=dict(l=50, r=20, t=36, b=36),
        legend=dict(bgcolor="rgba(0,0,0,0)", font_size=10,
                    orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    base.update(kwargs)
    return base


def alert_style(color):
    return {
        "background": color + "22",
        "border": "1px solid " + color,
        "color": color, "borderRadius": "6px",
        "padding": "6px 12px", "fontSize": "12px",
        "fontFamily": "monospace", "fontWeight": "600",
        "display": "inline-block",
    }


# -- Callback
@app.callback(
    Output("kpi-alt",        "children"),
    Output("kpi-spd",        "children"),
    Output("kpi-tmp",        "children"),
    Output("kpi-vs",         "children"),
    Output("kpi-fuel",       "children"),
    Output("phase-badge",    "children"),
    Output("phase-badge",    "style"),
    Output("packet-count",   "children"),
    Output("alert-fuel",     "children"),
    Output("alert-fuel",     "style"),
    Output("alert-tmp",      "children"),
    Output("alert-tmp",      "style"),
    Output("alert-vs",       "children"),
    Output("alert-vs",       "style"),
    Output("chart-alt-spd",  "figure"),
    Output("chart-attitude", "figure"),
    Output("chart-temp-fuel","figure"),
    Output("raw-data",       "children"),
    Input("interval",        "n_intervals"),
)
def update_all(n):
    history = receiver.get_history()
    latest  = receiver.get_latest()

    empty_fig = go.Figure(layout=dark_layout(
        title_text="Esperando datos del simulador C++...",
        title_font_color=TEXT_MUTED, title_font_size=12,
    ))
    no_alert = ("", {"display": "none"})
    no_phase_style = {
        "fontFamily": "monospace", "fontWeight": "700",
        "fontSize": "13px", "padding": "2px 10px",
        "borderRadius": "4px", "background": SURFACE2,
        "border": "1px solid " + RED, "color": RED,
    }

    if not latest or not history:
        return (
            "--", "--", "--", "--", "--",
            "NO SIGNAL", no_phase_style,
            "0 paquetes",
            *no_alert, *no_alert, *no_alert,
            empty_fig, empty_fig, empty_fig,
            "Sin datos aun...\nInicia el simulador C++.",
        )

    # KPIs
    alt  = f"{latest.alt:,.0f}"
    spd  = f"{latest.spd:,.0f}"
    tmp  = f"{latest.tmp:+.1f}"
    vs   = f"{latest.vs:+.1f}"
    fuel = f"{latest.fuel:.1f}"
    count = f"{receiver.packets_received:,} paquetes"

    # Phase badge
    p_color = PHASE_COLORS.get(latest.phase, TEXT)
    phase_style = {
        "fontFamily": "monospace", "fontWeight": "700",
        "fontSize": "13px", "padding": "2px 10px",
        "borderRadius": "4px",
        "background": p_color + "22",
        "border": "1px solid " + p_color,
        "color": p_color,
    }

    # Alertas
    fuel_a = ("!! FUEL BAJO",  alert_style(RED))    if latest.fuel < 20   else no_alert
    tmp_a  = ("!! TEMP ALTA",  alert_style(ORANGE)) if latest.tmp  > 40   else no_alert
    vs_a   = ("!! DESCENSO",   alert_style(RED))    if latest.vs   < -8   else no_alert

    # Series de tiempo
    ts_s = [(p.ts - history[0].ts) / 1000.0 for p in history]

    # Grafica 1: Altitud + Velocidad
    fig1 = go.Figure(layout=dark_layout(
        title_text="Altitud & Velocidad",
        title_font_size=12,
        yaxis=dict(title="Altitud (m)", showgrid=True, gridcolor=BORDER,
                   zeroline=False, tickfont=dict(size=10), color=TEXT_MUTED),
        yaxis2=dict(title="Velocidad (km/h)", overlaying="y", side="right",
                    showgrid=False, zeroline=False,
                    tickfont=dict(size=10), color=GREEN),
    ))
    fig1.add_trace(go.Scatter(
        x=ts_s, y=[p.alt for p in history],
        name="Altitud (m)", line=dict(color=ACCENT, width=2),
        fill="tozeroy", fillcolor="rgba(88, 166, 255, 0.10)",
    ))
    fig1.add_trace(go.Scatter(
        x=ts_s, y=[p.spd for p in history],
        name="Velocidad (km/h)", line=dict(color=GREEN, width=1.5),
        yaxis="y2",
    ))

    # Grafica 2: Orientacion
    fig2 = go.Figure(layout=dark_layout(
        title_text="Orientacion (Pitch / Roll)",
        title_font_size=12,
        yaxis=dict(title="Grados", showgrid=True, gridcolor=BORDER,
                   zeroline=True, zerolinecolor=BORDER,
                   tickfont=dict(size=10), color=TEXT_MUTED),
    ))
    fig2.add_trace(go.Scatter(x=ts_s, y=[p.pit for p in history],
                              name="Pitch", line=dict(color=YELLOW, width=1.5)))
    fig2.add_trace(go.Scatter(x=ts_s, y=[p.rol for p in history],
                              name="Roll",  line=dict(color=ORANGE, width=1.5)))

    # Grafica 3: Temperatura + Combustible
    fig3 = go.Figure(layout=dark_layout(
        title_text="Temperatura & Combustible",
        title_font_size=12,
        yaxis=dict(title="Temp (C)", showgrid=True, gridcolor=BORDER,
                   zeroline=False, tickfont=dict(size=10), color=TEXT_MUTED),
        yaxis2=dict(title="Fuel (%)", overlaying="y", side="right",
                    range=[0, 100], showgrid=False, zeroline=False,
                    tickfont=dict(size=10), color=PURPLE),
    ))
    fig3.add_trace(go.Scatter(
        x=ts_s, y=[p.tmp for p in history],
        name="Temperatura (C)", line=dict(color=YELLOW, width=1.5),
    ))
    fig3.add_trace(go.Scatter(
        x=ts_s, y=[p.fuel for p in history],
        name="Fuel (%)", line=dict(color=PURPLE, width=1.5, dash="dot"),
        yaxis="y2",
    ))

    # Raw data
    lines = [
        "Fase     : " + str(latest.phase),
        "Altitud  : " + format(latest.alt, ">10.2f") + " m",
        "Velocidad: " + format(latest.spd, ">10.2f") + " km/h",
        "Temp     : " + format(latest.tmp, ">+10.2f") + " C",
        "Pitch    : " + format(latest.pit, ">+10.2f") + " deg",
        "Roll     : " + format(latest.rol, ">+10.2f") + " deg",
        "Yaw      : " + format(latest.yaw, ">+10.2f") + " deg",
        "V.Vert   : " + format(latest.vs, ">+10.2f") + " m/s",
        "Fuel     : " + format(latest.fuel, ">10.1f") + " %",
        "Timestamp: " + str(latest.ts) + " ms",
    ]
    raw = "\n".join(lines)

    return (
        alt, spd, tmp, vs, fuel,
        latest.phase, phase_style,
        count,
        *fuel_a, *tmp_a, *vs_a,
        fig1, fig2, fig3,
        raw,
    )


if __name__ == "__main__":
    app.run(debug=False, port=8050, host="0.0.0.0")
