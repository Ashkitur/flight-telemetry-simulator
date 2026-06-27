# ✈️ Flight Telemetry Simulator

Proyecto académico para Avyonix — simulador de telemetría de vuelo en tiempo real.

## Arquitectura

```
┌─────────────────────────────┐        UDP (JSON)       ┌────────────────────────────┐
│  C++ Simulator              │ ─────────────────────→  │  Python Dashboard          │
│                             │        5005/udp          │                            │
│  • FlightSimulator class    │                          │  • TelemetryReceiver       │
│  • 7 fases de vuelo         │                          │  • Buffer circular 300 pts │
│  • Ruido gaussiano realista │                          │  • Dash + Plotly en vivo   │
│  • POSIX UDP socket         │                          │  • Alertas por umbrales    │
└─────────────────────────────┘                          └────────────────────────────┘
```

## Variables transmitidas

| Campo | Descripción | Unidad |
|-------|-------------|--------|
| `alt` | Altitud | m |
| `spd` | Velocidad horizontal | km/h |
| `tmp` | Temperatura | °C |
| `pit` | Pitch (cabeceo) | ° |
| `rol` | Roll (balanceo) | ° |
| `yaw` | Yaw (guiñada) | ° |
| `fuel`| Combustible restante | % |
| `vs`  | Velocidad vertical | m/s |
| `phase` | Fase de vuelo | — |

## Fases de vuelo

`GROUND` → `TAKEOFF` → `CLIMB` → `CRUISE` → `TURBULENCE` → `DESCENT` → `LANDING`

## Compilar y correr

### C++ (simulador)

```bash
cd cpp-simulator
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/simulator               # 127.0.0.1:5005 @ 10 Hz (default)
./build/simulator 127.0.0.1 5005 10  # host port hz
```

### Python (dashboard)

```bash
cd python-dashboard
pip install -r requirements.txt
python app.py
# Abre http://localhost:8050
```

## Protocolo JSON (un paquete)

```json
{
  "ts":    1750000000000,
  "alt":   9847.32,
  "spd":   852.10,
  "tmp":   -39.85,
  "pit":   1.73,
  "rol":   -0.42,
  "yaw":   90.00,
  "fuel":  92.3,
  "vs":    0.21,
  "phase": "CRUISE"
}
```

## Frecuencia y rendimiento

- Simulador emite a **10 Hz** por defecto (ajustable por parámetro).
- Dashboard refresca cada **150 ms** (≈ 6.7 fps visuales).
- Buffer: últimas **300 muestras** (~30 seg a 10 Hz).

---
*Desarrollado como demostración técnica de integración C++/Python en sistemas embebidos aeronáuticos.*
