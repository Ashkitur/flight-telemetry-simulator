
"""
receiver.py — Receptor UDP de telemetría en hilo separado.
Mantiene un buffer circular thread-safe.
"""
import socket
import json
import threading
from collections import deque
from dataclasses import dataclass, field
from typing import Optional
import time

MAX_HISTORY = 300   # ~30 seg a 10 Hz

@dataclass
class TelemetryPacket:
    ts:    int   = 0
    alt:   float = 0.0
    spd:   float = 0.0
    tmp:   float = 0.0
    pit:   float = 0.0
    rol:   float = 0.0
    yaw:   float = 0.0
    fuel:  float = 100.0
    vs:    float = 0.0
    phase: str   = "GROUND"


class TelemetryReceiver:
    def __init__(self, host: str = "0.0.0.0", port: int = 5005):
        self.host  = host
        self.port  = port
        self._lock = threading.Lock()
        self._history: deque[TelemetryPacket] = deque(maxlen=MAX_HISTORY)
        self._latest:  Optional[TelemetryPacket] = None
        self._running  = False
        self._thread:  Optional[threading.Thread] = None
        self._packets_received = 0

    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()
        print(f"[Receiver] Escuchando en {self.host}:{self.port}")

    def stop(self):
        self._running = False

    def get_latest(self) -> Optional[TelemetryPacket]:
        with self._lock:
            return self._latest

    def get_history(self) -> list[TelemetryPacket]:
        with self._lock:
            return list(self._history)

    @property
    def packets_received(self) -> int:
        return self._packets_received

    def _listen(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(1.0)
        sock.bind((self.host, self.port))

        while self._running:
            try:
                data, _ = sock.recvfrom(4096)
                raw = json.loads(data.decode("utf-8"))
                pkt = TelemetryPacket(**raw)
                with self._lock:
                    self._history.append(pkt)
                    self._latest = pkt
                    self._packets_received += 1
            except socket.timeout:
                continue
            except Exception as e:
                print(f"[Receiver] Error: {e}")

        sock.close()
