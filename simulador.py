"""Simulador del flujo en vivo: agrega una lectura nueva a data/flujo_en_vivo.csv cada pocos segundos.

Uso (en otra terminal, mientras corre el tablero):
    python simulador.py
    python simulador.py --intervalo 2 --maximo 300

Se detiene con Ctrl+C. Si no está corriendo, el tablero simula los datos por su cuenta.
"""
import argparse
import time
from datetime import datetime

import pandas as pd

import flujo

parser = argparse.ArgumentParser(description="Genera streams por minuto simulados.")
parser.add_argument("--intervalo", type=float, default=3, help="segundos entre lecturas")
parser.add_argument("--maximo", type=int, default=300, help="lecturas que se guardan en el archivo")
argumentos = parser.parse_args()

generador = flujo.generadorNavegador()
lecturas = pd.DataFrame(flujo.historiaInicial(40, generador, argumentos.intervalo), columns=flujo.columnasFlujo)
print(f"Escribiendo en {flujo.rutaFlujo} cada {argumentos.intervalo} s (Ctrl+C para parar)")

try:
    while True:
        lectura = flujo.nuevaLectura(datetime.now(), generador)
        lecturas = pd.concat([lecturas, pd.DataFrame([lectura])], ignore_index=True).tail(argumentos.maximo)
        rutaTemporal = flujo.rutaFlujo.with_suffix(".tmp")
        lecturas.to_csv(rutaTemporal, index=False)
        rutaTemporal.replace(flujo.rutaFlujo)  # cambio atómico: el tablero nunca lee un archivo a medias
        print(f"{lectura['momento']}  {lectura['streams_minuto']:>12,} streams/min  {lectura['evento']}")
        time.sleep(argumentos.intervalo)
except KeyboardInterrupt:
    print("Simulador detenido.")
