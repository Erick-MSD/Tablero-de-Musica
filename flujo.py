"""Flujo de datos simulado para el monitor en vivo.

Imita los streams por minuto del Top 200 global partiendo del promedio real de 2021.
Lo usa simulador.py (escribe un CSV que se actualiza solo) y, si ese archivo no existe,
el propio tablero genera las lecturas en el navegador.
"""
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

# Promedio diario real del Top 200 global en 2021 (agg_streams_pais_anio.csv) entre minutos del día
streamsDiariosBase = 270_463_000  # ≈ 2.7046e8
streamsPorMinutoBase = streamsDiariosBase / 1440

columnasFlujo = ["momento", "streams_minuto", "evento"]
rutaFlujo = Path(__file__).resolve().parent / "data" / "flujo_en_vivo.csv"
segundosVigencia = 15  # si el CSV no se actualizó en este tiempo, el simulador está apagado


def nuevaLectura(momento, generador):
    """Una lectura de streams por minuto con ciclo diario, ruido y estrenos ocasionales."""
    hora = momento.hour + momento.minute / 60
    ciclo = 1 + 0.22 * math.cos(2 * math.pi * (hora - 20) / 24)  # más escucha en la noche
    ruido = generador.gauss(1, 0.035)
    evento = ""
    if generador.random() < 0.04:
        ruido *= generador.uniform(1.15, 1.35)  # un estreno sube la escucha unos minutos
        evento = "Estreno"
    valor = streamsPorMinutoBase * ciclo * ruido
    return {"momento": momento.strftime("%Y-%m-%d %H:%M:%S"), "streams_minuto": round(valor), "evento": evento}


def historiaInicial(cuantas, generador, intervaloSegundos):
    """Lecturas hacia atrás para que la gráfica no arranque vacía."""
    ahora = datetime.now()
    return [nuevaLectura(ahora - timedelta(seconds=intervaloSegundos * i), generador) for i in range(cuantas, 0, -1)]


def leerArchivoFlujo(ruta=rutaFlujo):
    """Lee el CSV del simulador si existe y está vigente; si no, regresa None."""
    try:
        edad = datetime.now().timestamp() - ruta.stat().st_mtime
        if edad > segundosVigencia:
            return None
        return pd.read_csv(ruta)
    except (OSError, pd.errors.EmptyDataError):
        return None


def generadorNavegador(semilla=None):
    return random.Random(semilla)
