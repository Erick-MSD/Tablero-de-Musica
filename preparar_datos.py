"""Copia las tablas agregadas del cuaderno AEV a data/, quita lo que el tablero no usa y valida columnas.

Solo se corre en local, una vez, después de ejecutar el cuaderno.
"""
import json
import shutil
from pathlib import Path

import pandas as pd

carpetaOrigen = Path(r"D:\musica\salidas\tablas_tablero")
carpetaDestino = Path(__file__).resolve().parent / "data"
carpetaDestino.mkdir(exist_ok=True)

# Columnas que usa el tablero en cada tabla (las demás se quitan)
columnasPorArchivo = {
    "fact_ingresos_riaa.csv": ["anio", "formato_origen", "grupo_formato", "valor_ajustado_musd", "valor_nominal_musd"],
    "agg_ediciones_pais_anio_formato.csv": ["anio", "nombre_geo", "grupo_formato", "n_ediciones"],
    "agg_streams_pais_anio.csv": ["anio", "nombre_geo", "streams_top200"],
    "dim_pais.csv": ["pais_id", "nombre_geo", "iso3", "lat", "lon", "es_multipais"],
    "vw_indice_base_2017.csv": ["anio", "serie", "valor", "indice_base_2017"],
}

# Recorte de años para que los archivos pesen poco en stlite
anioMinimoDiscogs = 1960
anioMaximoDiscogs = 2025  # 2026 viene incompleto

for nombreArchivo, columnas in columnasPorArchivo.items():
    rutaOrigen = carpetaOrigen / nombreArchivo
    tabla = pd.read_csv(rutaOrigen, encoding="utf-8")

    faltantes = [c for c in columnas if c not in tabla.columns]
    if faltantes:
        raise ValueError(f"{nombreArchivo}: faltan columnas {faltantes}")

    tabla = tabla[columnas]
    if nombreArchivo == "agg_ediciones_pais_anio_formato.csv":
        tabla = tabla[tabla["anio"].between(anioMinimoDiscogs, anioMaximoDiscogs)]

    rutaDestino = carpetaDestino / nombreArchivo
    tabla.to_csv(rutaDestino, index=False, encoding="utf-8")
    tamanioKb = rutaDestino.stat().st_size / 1024
    print(f"{nombreArchivo:42s} {len(tabla):>7,} filas  {tamanioKb:8.1f} KB")

# Hallazgos del cuaderno, para validar el tablero
rutaHallazgos = carpetaOrigen.parent / "hallazgos.json"
shutil.copy(rutaHallazgos, carpetaDestino / "hallazgos.json")
print("hallazgos.json copiado:", len(json.loads(rutaHallazgos.read_text(encoding="utf-8"))), "claves")

# Países de Discogs o Spotify que el mapa no podrá ubicar
dimPais = pd.read_csv(carpetaDestino / "dim_pais.csv")
ediciones = pd.read_csv(carpetaDestino / "agg_ediciones_pais_anio_formato.csv")
streams = pd.read_csv(carpetaDestino / "agg_streams_pais_anio.csv")
paisesConIso = set(dimPais.loc[dimPais["iso3"].notna(), "nombre_geo"])
sinIso = (set(ediciones["nombre_geo"]) | set(streams["nombre_geo"])) - paisesConIso
print("Fuera del mapa (siguen en los totales):", sorted(sinIso))
