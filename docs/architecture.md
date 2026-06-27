# Decisiones de Arquitectura

## ¿Por qué UDP y no TCP?

Los sistemas de telemetría reales (ARINC 429, MIL-STD-1553) usan protocolos sin
confirmación porque priorizar la latencia baja sobre la entrega garantizada. Perder
un paquete es aceptable; recibir uno viejo no lo es. UDP replica ese comportamiento.

## ¿Por qué JSON y no binario?

Para este MVP, JSON facilita debugging sin herramientas adicionales. En producción
se usaría un formato binario empaquetado (FlatBuffers, Protobuf, o COBS+struct).

## ¿Por qué Dash y no tkinter o PyQT?

Dash produce una interfaz web accesible desde cualquier dispositivo de la red, lo
que es ideal para una demo. Un sistema de tierra real podría usar exactamente
esta arquitectura.

## Buffer circular

Se guardan las últimas 300 muestras en un `collections.deque(maxlen=300)`.
No crece indefinidamente y la consulta es O(1). El lock de threading protege
la lectura concurrente entre el hilo UDP y el hilo Dash.
