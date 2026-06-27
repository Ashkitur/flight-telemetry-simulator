#include <iostream>
#include <sstream>
#include <thread>
#include <chrono>
#include <winsock2.h>
#include <ws2tcpip.h>
#include "simulator.h"

std::string toJSON(const TelemetryData& d) {
    std::ostringstream ss;
    ss << "{"
       << "\"ts\":" << d.timestamp_ms << ","
       << "\"alt\":" << d.altitude << ","
       << "\"spd\":" << d.speed << ","
       << "\"tmp\":" << d.temperature << ","
       << "\"pit\":" << d.pitch << ","
       << "\"rol\":" << d.roll << ","
       << "\"yaw\":" << d.yaw << ","
       << "\"fuel\":" << d.fuel << ","
       << "\"vs\":" << d.vertical_speed << ","
       << "\"phase\":\"" << d.phase << "\""
       << "}";
    return ss.str();
}

int main() {
    std::cout << "SIM START " << __DATE__ << " " << __TIME__ << std::endl;

    WSADATA wsa;
    int wsa_result = WSAStartup(MAKEWORD(2, 2), &wsa);
    if (wsa_result != 0) {
        std::cerr << "WSAStartup failed: " << wsa_result << std::endl;
        return 1;
    }

    SOCKET sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock == INVALID_SOCKET) {
        std::cerr << "socket failed: " << WSAGetLastError() << std::endl;
        WSACleanup();
        return 1;
    }

    sockaddr_in dest{};
    dest.sin_family = AF_INET;
    dest.sin_port = htons(5005);
    inet_pton(AF_INET, "127.0.0.1", &dest.sin_addr);

    FlightSimulator sim;
    double dt = 0.1;

    std::cout << "Sending UDP to 127.0.0.1:5005" << std::endl;

    while (true) {
        TelemetryData data = sim.update(dt);
        std::string msg = toJSON(data);

        int sent = sendto(sock, msg.c_str(), (int)msg.size(), 0,
                          (sockaddr*)&dest, sizeof(dest));

        if (sent == SOCKET_ERROR) {
            std::cerr << "sendto failed: " << WSAGetLastError() << std::endl;
            closesocket(sock);
            WSACleanup();
            return 1;
        }

        std::cout << "[" << data.phase << "] "
                  << "alt=" << (int)data.altitude
                  << " spd=" << (int)data.speed
                  << " fuel=" << (int)data.fuel
                  << std::endl;

        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
}