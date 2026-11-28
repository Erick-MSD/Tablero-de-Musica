"""Dibuja el diagrama técnico de la solución (fuente de datos → Python → Streamlit → usuario)."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

colorEncabezado = "#0d366b"
colorTexto = "#0b0b0b"
colorSuave = "#5e5d57"
colorBorde = "#c9c7bf"
colorFondoCapa = "#f4f4f1"
colorStreaming = "#2a78d6"
colorVinilo = "#eb6834"
rutaSalida = Path(__file__).resolve().parent / "diagrama_arquitectura.png"

figura, eje = plt.subplots(figsize=(20, 8.6))
eje.set_xlim(0, 205)
eje.set_ylim(0, 86)
eje.axis("off")


def capa(x, ancho, titulo, numero):
    """Columna de fondo con su título."""
    eje.add_patch(FancyBboxPatch((x, 4), ancho, 70, boxstyle="round,pad=0,rounding_size=2",
                                 facecolor=colorFondoCapa, edgecolor="none"))
    eje.text(x + ancho / 2, 70.5, f"{numero}. {titulo}", ha="center", va="center", fontsize=12.5,
             fontweight="bold", color=colorEncabezado)


def caja(x, y, ancho, alto, titulo, lineas, color=colorEncabezado):
    """Caja blanca con borde de color a la izquierda, título y texto."""
    eje.add_patch(FancyBboxPatch((x, y), ancho, alto, boxstyle="round,pad=0,rounding_size=1.2",
                                 facecolor="white", edgecolor=colorBorde, linewidth=1))
    eje.add_patch(FancyBboxPatch((x, y), 1.1, alto, boxstyle="square,pad=0", facecolor=color, edgecolor="none"))
    eje.text(x + 2.6, y + alto - 2.6, titulo, ha="left", va="top", fontsize=10.5, fontweight="bold", color=colorTexto)
    eje.text(x + 2.6, y + alto - 6.4, "\n".join(lineas), ha="left", va="top", fontsize=8.8, color=colorSuave,
             linespacing=1.45)


def flecha(x1, y1, x2, y2, texto="", color=colorEncabezado, estilo="-"):
    eje.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16, color=color,
                                  linewidth=1.6, linestyle=estilo, shrinkA=0, shrinkB=0))
    if texto:
        eje.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.6, texto, ha="center", va="bottom", fontsize=8, color=colorSuave)


eje.text(2, 82, "Arquitectura del tablero \"Del streaming al vinilo\"", fontsize=17, fontweight="bold",
         color=colorEncabezado, va="center")
eje.text(2, 77.6, "Fuente de datos → procesamiento en Python → tablero Streamlit → usuario", fontsize=11,
         color=colorSuave, va="center")

# Posición de cada capa: (x, ancho)
capas = {"fuentes": (1, 28), "proceso": (37, 34), "datos": (79, 34), "app": (121, 33), "publica": (162, 42)}


def interior(nombre):
    x, ancho = capas[nombre]
    return x + 2, ancho - 4


capa(*capas["fuentes"], "Fuentes (Kaggle)", 1)
xF, aF = interior("fuentes")
caja(xF, 50, aF, 16, "RIAA Music Sales", ["MusicData.csv", "3,008 filas · EE.UU.", "Ingresos 1973–2019"])
caja(xF, 30, aF, 16, "Discogs Data Dumps", ["releases.csv · 4.7 GB", "19.4 M ediciones · CC0", "1950–2026"], colorVinilo)
caja(xF, 10, aF, 16, "Spotify Charts", ["charts.csv · 3.5 GB", "26.2 M filas · Top 200", "2017–2021"], colorStreaming)

capa(*capas["proceso"], "Procesamiento Python", 2)
xP, aP = interior("proceso")
caja(xP, 40, aP, 26, "Cuaderno AEV (local)", ["Descarga con kagglehub", "pandas por bloques de 250 mil", "PySpark para Spotify",
                                              "Limpieza: nulos, duplicados,", "años inválidos y Viral 50",
                                              "Agrega año × país × formato"])
caja(xP, 8, aP, 27, "Validación", ["Muestreo del 1 % de Discogs", "(error medio 0.64 pp)", "hallazgos.json",
                                    "preparar_datos.py: copia,", "recorta y valida los CSV",
                                    "validar.py: compara cifras"])

capa(*capas["datos"], "Datos del tablero", 3)
xD, aD = interior("datos")
caja(xD, 40, aD, 26, "Tablas agregadas", ["data/*.csv (menos de 1 MB)", "fact_ingresos_riaa", "agg_ediciones_pais_...",
                                           "agg_streams_pais_anio", "dim_pais", "Van dentro del repositorio"])
caja(xD, 8, aD, 27, "Flujo simulado en vivo", ["simulador.py escribe una", "lectura cada 3 s en",
                                                "flujo_en_vivo.csv", "Si no corre, flujo.py genera",
                                                "las lecturas en el tablero", "Base: promedio real de 2021"],
     colorStreaming)

capa(*capas["app"], "Tablero Streamlit", 4)
xA, aA = interior("app")
caja(xA, 40, aA, 26, "app.py + Plotly", ["KPIs, área apilada, índice,", "mapa, mapa de calor,", "barras 100 % y burbujas",
                                          "Monitor en vivo", "(st.fragment cada 3 s)", "Vistas: historia y ética"])
caja(xA, 8, aA, 27, "datos.py", ["Filtros y cálculos (pandas)", "Caché con st.cache_data", "Reglas de \"Global\" y",
                                  "\"Multinacional\"", "narrativa.py: textos"])

capa(*capas["publica"], "Publicación y usuario", 5)
xU, aU = interior("publica")
caja(xU, 46, aU, 20, "GitHub Pages + stlite", ["index.html corre Streamlit en el", "navegador (Pyodide), sin servidor",
                                                "erick-msd.github.io/Tablero-de-Musica"])
caja(xU, 29, aU, 13, "En local u opcional", ["streamlit run app.py", "Render (Web Service)"])
caja(xU, 6, aU, 19, "Usuario", ["Disqueras, tiendas y artistas", "Filtra periodo, país, formato", "Lee la historia, descarga CSV"],
     colorVinilo)

# Flechas entre capas
finF, iniP = xF + aF, xP
for y in (58, 38, 18):
    flecha(finF, y, iniP, 53)
flecha(xP + aP, 53, xD, 53, "CSV")
flecha(xP + aP / 2, 40, xP + aP / 2, 35)
flecha(xD + aD, 53, xA, 53, "lee")
flecha(xD + aD, 22, xA, 46, "cada 3 s", colorStreaming, "--")
flecha(xA + aA / 2, 35, xA + aA / 2, 40)
flecha(xA + aA, 56, xU, 56, "push")
flecha(xA + aA, 46, xU, 36)
flecha(xU + aU / 2, 46, xU + aU / 2, 42)
flecha(xU + aU / 2, 29, xU + aU / 2, 25)

figura.savefig(rutaSalida, dpi=200, bbox_inches="tight", facecolor="white")
print("Guardado en", rutaSalida)
