
#include "simulator.h"
#include <chrono>

FlightSimulator::FlightSimulator()
    : current_phase_(FlightPhase::GROUND),
      altitude_(0), speed_(0), temperature_(22.0),
      pitch_(0), roll_(0), yaw_(90.0),
      fuel_(100.0), vertical_speed_(0), phase_time_(0),
      rng_(std::random_device{}()),
      noise_(0.0, 1.0)
{}

void FlightSimulator::setPhase(FlightPhase phase) {
    current_phase_ = phase;
    phase_time_ = 0;
}

double FlightSimulator::clamp(double v, double lo, double hi) const {
    return v < lo ? lo : v > hi ? hi : v;
}

std::string FlightSimulator::phaseToString(FlightPhase p) const {
    switch(p) {
        case FlightPhase::GROUND:     return "GROUND";
        case FlightPhase::TAKEOFF:    return "TAKEOFF";
        case FlightPhase::CLIMB:      return "CLIMB";
        case FlightPhase::CRUISE:     return "CRUISE";
        case FlightPhase::TURBULENCE: return "TURBULENCE";
        case FlightPhase::DESCENT:    return "DESCENT";
        case FlightPhase::LANDING:    return "LANDING";
        default: return "UNKNOWN";
    }
}

void FlightSimulator::updatePhaseAuto() {
    switch (current_phase_) {
        case FlightPhase::GROUND:
            if (phase_time_ > 5.0) setPhase(FlightPhase::TAKEOFF); break;
        case FlightPhase::TAKEOFF:
            if (altitude_ > 300) setPhase(FlightPhase::CLIMB); break;
        case FlightPhase::CLIMB:
            if (altitude_ > 9000) setPhase(FlightPhase::CRUISE); break;
        case FlightPhase::CRUISE:
            if (phase_time_ > 30.0) setPhase(FlightPhase::TURBULENCE); break;
        case FlightPhase::TURBULENCE:
            if (phase_time_ > 15.0) setPhase(FlightPhase::DESCENT); break;
        case FlightPhase::DESCENT:
            if (altitude_ < 500) setPhase(FlightPhase::LANDING); break;
        case FlightPhase::LANDING:
            if (altitude_ <= 0) setPhase(FlightPhase::GROUND); break;
    }
}

TelemetryData FlightSimulator::update(double dt) {
    phase_time_ += dt;
    fuel_ -= 0.002 * dt;
    fuel_ = clamp(fuel_, 0.0, 100.0);

    double n = noise_(rng_);

    switch (current_phase_) {
        case FlightPhase::GROUND:
            speed_          = clamp(speed_ + noise_(rng_)*0.1, 0, 5);
            altitude_       = 0;
            pitch_          = 0;
            roll_           = noise_(rng_) * 0.2;
            temperature_    = 22.0 + noise_(rng_) * 0.3;
            vertical_speed_ = 0;
            break;

        case FlightPhase::TAKEOFF:
            speed_          = clamp(speed_ + 8*dt + n*0.5, 0, 300);
            altitude_       = clamp(altitude_ + 2*dt*dt + n*0.2, 0, 500);
            pitch_          = clamp(pitch_ + 1.5*dt, 0, 18);
            roll_           = n * 1.5;
            vertical_speed_ = clamp(vertical_speed_ + 1.5*dt, 0, 12);
            temperature_    = 22.0 - altitude_/500 * 3 + n*0.5;
            break;

        case FlightPhase::CLIMB:
            speed_          = clamp(speed_ + 1.5*dt + n*0.3, 200, 860);
            altitude_       = clamp(altitude_ + vertical_speed_*dt + n*0.5, 0, 12500);
            vertical_speed_ = clamp(vertical_speed_ + 0.5*dt, 5, 18);
            pitch_          = clamp(pitch_ - 0.3*dt + n*0.5, 5, 18);
            roll_           = n * 2.0;
            temperature_    = 22.0 - altitude_/1000 * 6.5 + n*0.5;
            break;

        case FlightPhase::CRUISE:
            speed_          = 850 + n * 5;
            altitude_       = 10000 + n * 30;
            vertical_speed_ = n * 0.5;
            pitch_          = 2.0 + n * 0.5;
            roll_           = n * 1.0;
            temperature_    = -40.0 + n * 0.8;
            break;

        case FlightPhase::TURBULENCE:
            speed_          = 820 + n * 30;
            altitude_       = 9800 + n * 300;
            vertical_speed_ = n * 8;
            pitch_          = n * 10;
            roll_           = n * 15;
            yaw_            += n * 3;
            temperature_    = -40 + n * 3;
            break;

        case FlightPhase::DESCENT:
            speed_          = clamp(speed_ - 0.8*dt + n*0.5, 250, 860);
            altitude_       = clamp(altitude_ - vertical_speed_*dt, 0, 12000);
            vertical_speed_ = clamp(vertical_speed_ + 0.3*dt, 5, 15);
            pitch_          = -3.0 + n * 1.0;
            roll_           = n * 2.0;
            temperature_    = -40.0 + (10000-altitude_)/10000 * 62 + n*0.5;
            break;

        case FlightPhase::LANDING:
            speed_          = clamp(speed_ - 10*dt, 0, 260);
            altitude_       = clamp(altitude_ - 5*dt, 0, 500);
            vertical_speed_ = clamp(vertical_speed_ - 2*dt, -10, 0);
            pitch_          = clamp(pitch_ - 1*dt, -5, 5);
            roll_           = n * 0.5;
            temperature_    = 22.0 + n * 0.5;
            break;
    }

    updatePhaseAuto();

    auto now = std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();

    return TelemetryData {
        altitude_, speed_, temperature_,
        pitch_, roll_, yaw_,
        fuel_, vertical_speed_,
        phaseToString(current_phase_),
        now
    };
}
