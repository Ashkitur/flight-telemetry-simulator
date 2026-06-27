
#pragma once
#include <string>
#include <cmath> //estos include me salen en rojo en simulator h
#include <random>
#include <chrono>

enum class FlightPhase {
    GROUND, TAKEOFF, CLIMB, CRUISE, TURBULENCE, DESCENT, LANDING
};

struct TelemetryData {
    double altitude;        // metros
    double speed;           // km/h
    double temperature;     // °C cabina
    double pitch;           // grados
    double roll;            // grados
    double yaw;             // grados
    double fuel;            // porcentaje
    double vertical_speed;  // m/s
    std::string phase;
    long long timestamp_ms;
};

class FlightSimulator {
public:
    FlightSimulator();
    TelemetryData update(double dt);
    void setPhase(FlightPhase phase);
    FlightPhase getPhase() const { return current_phase_; }

private:
    FlightPhase current_phase_;
    double altitude_, speed_, temperature_, pitch_, roll_, yaw_, fuel_;
    double vertical_speed_, phase_time_;
    std::mt19937 rng_;
    std::normal_distribution<double> noise_;

    double clamp(double v, double lo, double hi) const;
    std::string phaseToString(FlightPhase p) const;
    void updatePhaseAuto();
};
