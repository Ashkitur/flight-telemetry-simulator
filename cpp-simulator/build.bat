@echo off
echo Compilando simulador...
g++ -std=c++17 -O2 -o simulator.exe src/main.cpp src/simulator.cpp -I include -lws2_32
if %errorlevel% == 0 (
    echo.
    echo Compilado exitosamente: simulator.exe
    echo Corre con: simulator.exe
) else (
    echo ERROR al compilar.
)
