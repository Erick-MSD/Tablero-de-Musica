"""Compara las cifras del tablero (filtros por defecto) con los hallazgos del cuaderno AEV."""
import json
from pathlib import Path

import datos

tablas = datos.cargarTablas()
hallazgos = json.loads((Path(__file__).resolve().parent / "data" / "hallazgos.json").read_text(encoding="utf-8"))
anioInicio, anioFin = 1973, 2025
todosFormatos = datos.ordenFormatos
medida = "Ajustado por inflación"

revisiones = []

kpi1 = datos.kpiStreamingPct(tablas, anioFin, medida)
revisiones.append(("KPI 1 streaming % en 2019", round(kpi1["valor"], 1), hallazgos["riaa_participacion_streaming_ultimo_anio_pct"]))

ingresos, _ = datos.tablaIngresos(tablas, anioInicio, anioFin, todosFormatos, medida)
revisiones.append(("Pico del CD en RIAA", datos.picoCd(ingresos)[0], hallazgos["riaa_anio_pico_cd"]))

indice, _ = datos.tablaIndice(tablas, anioInicio, anioFin, [], todosFormatos)
final = indice[indice["anio"] == 2021].set_index("formato")["indice"].round(1)
revisiones.append(("Índice 2021 streams", final["Streaming"], hallazgos["indice_2021_Streams Spotify (Top 200 global)"]))
revisiones.append(("Índice 2021 vinilo", final["Vinilo"], hallazgos["indice_2021_Ediciones en vinilo (Discogs)"]))
revisiones.append(("Índice 2021 CD", final["CD"], hallazgos["indice_2021_Ediciones en CD (Discogs)"]))

ancha = datos.edicionesPorFormatoAnio(tablas, [])
revisiones.append(("Pico del CD en Discogs", int(ancha["CD"].idxmax()), hallazgos["discogs_anio_pico_cd"]))
viniloGana = ancha.index[ancha["Vinilo"] > ancha["CD"]]
primerAnio = int(min(a for a in viniloGana if (ancha.loc[a:, "Vinilo"] > ancha.loc[a:, "CD"]).all()))
revisiones.append(("Vinilo supera al CD desde", primerAnio, hallazgos["discogs_anio_vinilo_supera_cd"]))
revisiones.append(("Mínimo del vinilo en Discogs", int(ancha.loc[2000:, "Vinilo"].idxmin()), hallazgos["discogs_anio_minimo_vinilo"]))

todoBien = True
for nombre, obtenido, esperado in revisiones:
    coincide = obtenido == esperado
    todoBien &= coincide
    print(f"{'OK ' if coincide else 'MAL'}  {nombre:32s} tablero={obtenido}  cuaderno={esperado}")
print("Todo coincide." if todoBien else "Hay diferencias.")
