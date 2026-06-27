cmake_minimum_required(VERSION 3.16)
project(FlightTelemetrySimulator CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Release por defecto para mejor rendimiento
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CMAKE_CXX_FLAGS_RELEASE "-O2")

include_directories(include)

add_executable(simulator
    src/main.cpp
    src/simulator.cpp
)

# POSIX threads (para Linux/macOS)
find_package(Threads REQUIRED)
target_link_libraries(simulator Threads::Threads)

message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
