"""Tablero "Del streaming al vinilo". Corre igual con `streamlit run app.py` y dentro de stlite."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from datetime import datetime

import datos
import flujo
from narrativa import eticaTexto, historiaTexto, kpisNegocio

# Diseño
coloresFormato = {
    "Streaming": "#2a78d6", "Vinilo": "#eb6834", "CD": "#1baf7a", "Cassette": "#eda100",
    "Descarga digital": "#e87ba4", "Video": "#008300", "Otros físicos": "#a8a69e", "Otros ingresos": "#cfcdc4",
}
colorEncabezado = "#0d366b"
colorTexto = "#0b0b0b"
colorTextoSuave = "#6b6a64"
colorFondoTarjeta = "#fcfcfb"
colorFondoPagina = "#f4f4f1"
colorBorde = "#e2e1dc"
colorRejilla = "#ecebe6"
colorTierra = "#ecebe7"
colorSube = "#1a7f37"
colorBaja = "#c62828"
escalaMagnitud = "Oranges"
altoFila2 = 400
altoFila3 = 420
fuenteBase = "Source Sans Pro, Arial, sans-serif"

# Plantilla de Plotly: plotly_white con rejilla tenue y leyenda arriba a la izquierda
plantilla = go.layout.Template(pio.templates["plotly_white"])
plantilla.layout.update(
    font=dict(family=fuenteBase, color=colorTexto, size=12),
    xaxis=dict(gridcolor=colorRejilla, zeroline=False),
    yaxis=dict(gridcolor=colorRejilla, zeroline=False),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title=None, font=dict(size=12)),
    hoverlabel=dict(font_family=fuenteBase, bgcolor="white"),
    paper_bgcolor="white", plot_bgcolor="white",
)
pio.templates["tablero"] = plantilla
pio.templates.default = "tablero"
configGrafica = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}

st.set_page_config(page_title="Del streaming al vinilo", page_icon="💿", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(
    f"""<style>
    .stApp {{ background: {colorFondoPagina}; }}
    .block-container, [data-testid="stMainBlockContainer"] {{ padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1800px; }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    .leyenda {{ display: flex; gap: 18px; align-items: center; flex-wrap: wrap; font-size: .85rem; margin: 6px 0 -4px; }}
    .leyenda .rampa {{ display: inline-flex; vertical-align: middle; margin: 0 4px; }}
    .leyenda .rampa span {{ width: 12px; height: 10px; display: inline-block; }}
    .leyenda .punto {{ width: 12px; height: 12px; border-radius: 50%; display: inline-block; vertical-align: middle;
                       background: {coloresFormato["Streaming"]}; opacity: .7; margin-right: 4px; }}
    [class*="st-key-tarjeta"] {{ background: white; border: 1px solid {colorBorde}; border-radius: 10px; padding: 16px 18px;
                                transition: border-color .2s ease; }}
    [class*="st-key-tarjeta"]:hover {{ border-color: #c9c7bf; }}
    /* Sin parpadeo gris mientras se recalcula: la gráfica anterior se queda visible */
    [data-stale="true"], .stale-element {{ opacity: 1 !important; transition: none !important; }}
    [data-testid="stSidebar"] {{ background: white; border-right: 1px solid {colorBorde}; }}
    .banner {{ background: {colorEncabezado}; color: white; padding: 18px 26px; border-radius: 10px;
               display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .banner h1 {{ color: white; font-size: 1.75rem; margin: 0; padding: 0; line-height: 1.25; }}
    .banner .sub {{ font-size: 1rem; opacity: .9; margin-top: 4px; }}
    .banner .lado {{ font-size: .85rem; opacity: .9; text-align: right; margin-left: auto; }}
    .kpi {{ background: white; border: 1px solid {colorBorde}; border-left: 5px solid; border-radius: 10px;
            padding: 12px 16px; min-height: 118px; transition: border-color .2s ease; }}
    .kpi:hover {{ border-top-color: #c9c7bf; border-right-color: #c9c7bf; border-bottom-color: #c9c7bf; }}
    .kpi .etiqueta {{ font-size: .95rem; color: #3b3a36; }}
    .kpi .fila {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .kpi .valor {{ font-size: 2.1rem; font-weight: 700; color: {colorTexto}; white-space: nowrap; }}
    .kpi .delta {{ font-size: .85rem; }}
    .enc {{ margin-bottom: 2px; }}
    .enc .tit {{ font-weight: 700; font-size: 1.12rem; color: {colorEncabezado}; line-height: 1.3; }}
    .enc .sub {{ font-size: .86rem; color: {colorTextoSuave}; }}
    .aviso {{ font-size: .8rem; color: {colorTextoSuave}; margin-top: -6px; }}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def cargar():
    return datos.cargarTablas()


@st.cache_data(show_spinner=False, max_entries=300)
def calculo(nombreFuncion, *argumentos):
    """Corre una función de datos.py y guarda el resultado; si se repiten los filtros, responde al instante."""
    return getattr(datos, nombreFuncion)(cargar(), *argumentos)


tablas = cargar()

# ---------- Encabezado ----------
st.markdown(
    """<div class="banner">
      <div><h1>Del streaming al vinilo: ¿cómo conviven hoy los formatos de la música?</h1>
      <div class="sub">Tablero de análisis visual · Ingresos (RIAA, EE.UU.), ediciones (Discogs, mundo) y streaming (Spotify Charts)</div></div>
      <div class="lado">Datos actualizados: sep-2026<br>Visualización de datos masivos · Tecmilenio</div>
    </div>""",
    unsafe_allow_html=True,
)
st.write("")

# ---------- Filtros ----------
filtrosPorDefecto = {"periodo": (1973, 2025), "paises": [], "formatos": list(datos.ordenFormatos),
                     "medida": "Ajustado por inflación"}
for clave, valor in filtrosPorDefecto.items():
    st.session_state.setdefault(clave, valor)


def restablecerFiltros():
    for clave, valor in filtrosPorDefecto.items():
        st.session_state[clave] = valor


with st.sidebar:
    st.header("Filtros")
    anioInicio, anioFin = st.slider("Periodo", min_value=1960, max_value=2025, key="periodo")
    paises = st.multiselect("País / región", datos.listaPaises(tablas), key="paises",
                            format_func=datos.enEspanol, placeholder="Todos los países")
    formatos = st.multiselect("Formato", datos.ordenFormatos, key="formatos", placeholder="Elige formatos")
    opcionesMedida = ["Nominal", "Ajustado por inflación"]
    if hasattr(st, "segmented_control"):
        st.segmented_control("Valor (solo RIAA)", opcionesMedida, key="medida")
    else:
        st.radio("Valor (solo RIAA)", opcionesMedida, key="medida", horizontal=True)
    medida = st.session_state["medida"] or filtrosPorDefecto["medida"]  # el control segmentado puede quedar vacío
    st.button("Restablecer filtros", on_click=restablecerFiltros)
    st.caption("Sin países elegidos se usan todas las ediciones de Discogs (también las multinacionales) "
               "y el Top 200 global de Spotify. Con países elegidos se suman solo esos.")

paises = tuple(paises)
formatos = tuple(formatos)

if not formatos:
    st.warning("Elige al menos un formato para ver las gráficas.")


def numeroCorto(valor):
    """Escribe cifras grandes en millones o miles de millones."""
    if valor is None or pd.isna(valor):
        return "Sin datos"
    if abs(valor) >= 1e9:
        return f"{valor / 1e9:,.1f} mil M"
    if abs(valor) >= 1e6:
        return f"{valor / 1e6:,.1f} M"
    return f"{valor:,.0f}"


def textoDelta(delta, unidad, anio, extra=""):
    """Flecha, cambio y año de comparación, en verde o rojo."""
    if delta is None or pd.isna(delta):
        return f'<span style="color:{colorTextoSuave}">Sin año anterior para comparar</span>'
    color, flecha = (colorSube, "▲") if delta >= 0 else (colorBaja, "▼")
    return f'<span style="color:{color}">{flecha} {delta:+,.1f} {unidad} vs. {anio - 1}{extra}</span>'


def minigrafica(serie, color, ancho=130, alto=44):
    """Línea pequeña en SVG con un punto en el último año."""
    serie = serie.dropna()
    if len(serie) < 2:
        return ""
    valores = serie.to_numpy(dtype=float)
    minimo, maximo = valores.min(), valores.max()
    rango = maximo - minimo or 1
    xs = np.linspace(3, ancho - 4, len(valores))
    ys = alto - 4 - (valores - minimo) / rango * (alto - 8)
    puntos = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    return (f'<svg width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" aria-hidden="true">'
            f'<polyline points="{puntos}" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.5" fill="{color}"/></svg>')


def tarjetaKpi(columna, etiqueta, valor, delta, color, serie, ayuda):
    columna.markdown(
        f"""<div class="kpi" style="border-left-color:{color}" title="{ayuda}">
          <div class="etiqueta">{etiqueta}</div>
          <div class="fila"><div class="valor">{valor}</div>{minigrafica(serie, color)}</div>
          <div class="delta">{delta}</div>
        </div>""",
        unsafe_allow_html=True,
    )


# ---------- Monitor en vivo (flujo simulado) ----------
intervaloVivo = 3  # segundos entre actualizaciones
lecturasVisibles = 60


def lecturasEnVivo():
    """Usa el CSV de simulador.py si está corriendo; si no, genera las lecturas aquí mismo."""
    lecturas = flujo.leerArchivoFlujo()
    if lecturas is not None and not lecturas.empty:
        return lecturas, "archivo data/flujo_en_vivo.csv (simulador.py)"
    if "flujoNavegador" not in st.session_state:
        st.session_state["generadorVivo"] = flujo.generadorNavegador()
        st.session_state["flujoNavegador"] = flujo.historiaInicial(40, st.session_state["generadorVivo"], intervaloVivo)
    st.session_state["flujoNavegador"].append(flujo.nuevaLectura(datetime.now(), st.session_state["generadorVivo"]))
    st.session_state["flujoNavegador"] = st.session_state["flujoNavegador"][-lecturasVisibles * 3:]
    return pd.DataFrame(st.session_state["flujoNavegador"]), "simulación dentro del tablero"


def monitorEnVivo():
    lecturas, fuente = lecturasEnVivo()
    lecturas = lecturas.tail(lecturasVisibles).assign(momento=lambda t: pd.to_datetime(t["momento"]))
    actual = lecturas["streams_minuto"].iloc[-1]
    anterior = lecturas["streams_minuto"].iloc[-2] if len(lecturas) > 1 else actual
    cambio = (actual / anterior - 1) * 100 if anterior else 0
    promedio = lecturas["streams_minuto"].mean()
    estrenos = int((lecturas["evento"].fillna("") == "Estreno").sum())
    color, flecha = (colorSube, "▲") if cambio >= 0 else (colorBaja, "▼")

    colActual, colDia = st.columns(2)
    colActual.markdown(
        f"""<div class="kpi" style="border-left-color:{coloresFormato['Streaming']}">
          <div class="etiqueta">Streams en el último minuto</div>
          <div class="valor">{actual:,.0f}</div>
          <div class="delta"><span style="color:{color}">{flecha} {cambio:+.1f} % vs. lectura anterior</span></div>
        </div>""", unsafe_allow_html=True)
    colDia.markdown(
        f"""<div class="kpi" style="border-left-color:{colorEncabezado}">
          <div class="etiqueta">Proyección del día a este ritmo</div>
          <div class="valor">{numeroCorto(promedio * 1440)}</div>
          <div class="delta">Estrenos en la ventana: {estrenos}</div>
        </div>""", unsafe_allow_html=True)

    figVivo = go.Figure()
    figVivo.add_trace(go.Scatter(
        x=lecturas["momento"], y=lecturas["streams_minuto"], mode="lines", name="Streams por minuto",
        line=dict(color=coloresFormato["Streaming"], width=2), fill="tozeroy", fillcolor="rgba(42,120,214,0.08)",
        hovertemplate="%{x|%H:%M:%S}<br>%{y:,.0f} streams/min<extra></extra>",
    ))
    figVivo.add_trace(go.Scatter(
        x=lecturas["momento"], y=lecturas["streams_minuto"].rolling(10, min_periods=1).mean(), mode="lines",
        name="Promedio móvil (10)", line=dict(color=colorEncabezado, width=1.5, dash="dot"), hoverinfo="skip",
    ))
    picos = lecturas[lecturas["evento"].fillna("") == "Estreno"]
    figVivo.add_trace(go.Scatter(
        x=picos["momento"], y=picos["streams_minuto"], mode="markers", name="Estreno",
        marker=dict(color=colorEncabezado, size=8, symbol="diamond"), hovertemplate="Estreno<extra></extra>",
    ))
    minimo, maximo = lecturas["streams_minuto"].min(), lecturas["streams_minuto"].max()
    figVivo.update_layout(height=250, margin=dict(t=30, b=0),
                          yaxis=dict(range=[minimo * 0.9, maximo * 1.05], title=None),
                          xaxis=dict(tickformat="%H:%M:%S", showgrid=False))
    st.plotly_chart(figVivo, config=configGrafica, key="graficaVivo")
    aviso(f"Última lectura: {lecturas['momento'].iloc[-1]:%H:%M:%S} · Fuente: {fuente}. "
          "Los datos son simulados a partir del promedio real de 2021.")


# Selector de vista: guarda su estado, así el monitor en vivo no regresa la página a la primera vista
vistas = ["Tablero", "La historia", "Método y ética"]
st.session_state.setdefault("vista", vistas[0])
if hasattr(st, "segmented_control"):
    st.segmented_control("Vista", vistas, key="vista", label_visibility="collapsed")
else:
    st.radio("Vista", vistas, key="vista", horizontal=True, label_visibility="collapsed")
vista = st.session_state["vista"] or vistas[0]

if vista == "Tablero":
    # ---------- KPI ----------
    kpi1 = calculo("kpiStreamingPct", anioFin, medida)
    kpi2 = calculo("kpiIngresosVinilo", anioFin, medida)
    kpi3 = calculo("kpiEdicionesVinilo", anioFin, paises)
    kpi4 = calculo("kpiStreams", anioFin, paises)
    etiquetaMedida = "ajustado" if medida != "Nominal" else "nominal"
    lugarStreams = "Top 200 global" if not paises else f"suma de {len(paises)} país(es)"

    historiaVinilo = calculo("historiaKpi", "ingresosVinilo", kpi2["anio"], medida, paises, 100)
    rachaVinilo = datos.aniosSeguidosAlAlza(historiaVinilo, kpi2["anio"])
    extraRacha = f" · {rachaVinilo} años seguidos al alza" if rachaVinilo >= 2 else ""

    columnasKpi = st.columns(4)
    tarjetaKpi(
        columnasKpi[0], f"Streaming: participación en ingresos EE.UU. ({kpi1['anio']})",
        "Sin datos" if pd.isna(kpi1["valor"]) else f"{kpi1['valor']:.1f} %",
        textoDelta(kpi1["delta"], "pp", kpi1["anio"]), coloresFormato["Streaming"],
        calculo("historiaKpi", "streamingPct", kpi1["anio"], medida, paises),
        f"RIAA, valor {etiquetaMedida}. Solo EE.UU., hasta 2019.",
    )
    tarjetaKpi(
        columnasKpi[1], f"Ingresos por vinilo EE.UU. ({kpi2['anio']})",
        "Sin datos" if pd.isna(kpi2["valor"]) else f"US$ {kpi2['valor']:,.0f} M",
        textoDelta(kpi2["delta"], "%", kpi2["anio"], extraRacha), coloresFormato["Vinilo"],
        historiaVinilo.loc[kpi2["anio"] - 11:], f"RIAA, millones de dólares, valor {etiquetaMedida}. Hasta 2019.",
    )
    tarjetaKpi(
        columnasKpi[2], f"Ediciones en vinilo publicadas, Discogs ({kpi3['anio']})",
        f"{kpi3['valor']:,.0f}",
        textoDelta(kpi3["delta"], "%", kpi3["anio"]), coloresFormato["Vinilo"],
        calculo("historiaKpi", "edicionesVinilo", kpi3["anio"], medida, paises),
        "Ediciones publicadas en el año, no unidades vendidas. Hasta 2025.",
    )
    tarjetaKpi(
        columnasKpi[3], f"Streams del Top 200 de Spotify ({kpi4['anio']})",
        numeroCorto(kpi4["valor"]),
        textoDelta(kpi4["delta"], "%", kpi4["anio"]), coloresFormato["Streaming"],
        calculo("historiaKpi", "streams", kpi4["anio"], medida, paises),
        f"Suma de los streams diarios ({lugarStreams}). Cobertura 2017–2021.",
    )
    st.write("")


    def encabezado(titulo, subtitulo):
        st.markdown(
            f"""<div class="enc">
            <div><div class="tit">{titulo}</div><div class="sub">{subtitulo}</div></div></div>""",
            unsafe_allow_html=True,
        )


    def aviso(texto):
        st.markdown(f'<div class="aviso">{texto}</div>', unsafe_allow_html=True)


    tonosNaranja = ["#fee6ce", "#fdd0a2", "#fdae6b", "#fd8d3c", "#f16913", "#d94801", "#a63603", "#7f2704"]


    def leyendaRampa(minimo, maximo, titulo, conBurbuja=False):
        """Leyenda en HTML: rampa de naranjas con el valor real menor y mayor (escala log)."""
        rampa = "".join(f'<span style="background:{tono}"></span>' for tono in tonosNaranja)
        burbuja = '<span><span class="punto"></span>Streams top-200 (área ∝ streams)</span>' if conBurbuja else ""
        st.markdown(
            f"""<div class="leyenda"><span>{minimo:,.0f}<span class="rampa">{rampa}</span>{maximo:,.0f}
            &nbsp;{titulo}</span>{burbuja}</div>""",
            unsafe_allow_html=True,
        )


    # ---------- Fila 2 ----------
    columnaV2, columnaV3 = st.columns([3, 2])

    with columnaV2, st.container(key="tarjetaV2"):
        tablaV2, periodoV2 = calculo("tablaIngresos", anioInicio, anioFin, formatos, medida)
        encabezado(f"Ingresos de la música grabada por formato, EE.UU. {datos.textoPeriodo(periodoV2)}",
                   f"Área apilada · RIAA · valor {etiquetaMedida} · pasa el cursor para ver el desglose del año")
        if tablaV2.empty:
            st.info("No hay datos de RIAA para este periodo o estos formatos (cobertura 1973–2019).")
        else:
            tablaV2 = tablaV2.assign(ingresos_milesm=tablaV2["ingresos_musd"] / 1000)
            figV2 = go.Figure()
            for formato in [f for f in datos.ordenFormatos if f in tablaV2["grupo_formato"].unique()]:
                serie = tablaV2[tablaV2["grupo_formato"] == formato]
                figV2.add_trace(go.Scatter(
                    x=serie["anio"], y=serie["ingresos_milesm"], name=formato, mode="lines", stackgroup="uno",
                    line=dict(width=0.5, color=coloresFormato[formato]), fillcolor=coloresFormato[formato],
                    hovertemplate="%{y:,.2f} mil M",
                ))
            totalAnio = tablaV2.groupby("anio")["ingresos_milesm"].sum()
            pico = datos.picoCd(tablaV2)
            if pico:
                anioPico = pico[0]
                figV2.add_annotation(x=anioPico, y=totalAnio[anioPico], text=f"Pico del CD ({anioPico})",
                                     showarrow=True, arrowhead=0, ax=0, ay=-28, font=dict(color=colorTexto))
            descargas = tablaV2[tablaV2["grupo_formato"] == "Descarga digital"]
            if not descargas.empty and descargas["ingresos_milesm"].max() > 0:
                anioDescargas = int(descargas.loc[descargas["ingresos_milesm"].idxmax(), "anio"])
                figV2.add_annotation(x=anioDescargas, y=totalAnio[anioDescargas], text="Era de las descargas",
                                     showarrow=True, arrowhead=0, ax=30, ay=-40, font=dict(color=colorTexto))
            figV2.update_layout(
                height=altoFila2, hovermode="x unified", yaxis_title="US$ miles de millones",
                legend=dict(traceorder="normal"),
                xaxis=dict(range=[periodoV2[0], periodoV2[1]], showspikes=True, spikemode="across",
                           spikedash="dot", spikethickness=1, spikecolor="#555"),
            )
            st.plotly_chart(figV2, config=configGrafica)
        aviso("RIAA: solo EE.UU., hasta 2019. El filtro de país no aplica.")

    with columnaV3, st.container(key="tarjetaV3"):
        tablaV3, periodoV3 = calculo("tablaIndice", anioInicio, anioFin, paises, formatos)
        baseIndice = periodoV3[0] if periodoV3 else 2017
        encabezado(f"¿Crecen juntos? Índice {baseIndice} = 100",
                   f"Líneas · Spotify + Discogs · periodo común {datos.textoPeriodo(periodoV3)}")
        if tablaV3.empty:
            st.info("No hay datos para el índice en este periodo (cobertura 2017–2021) o con estos filtros.")
        else:
            figV3 = go.Figure()
            figV3.add_hline(y=100, line=dict(color="#b5b3ab", width=1.5))
            figV3.add_annotation(x=periodoV3[1], y=100, text="base 100", xanchor="left", xshift=8, yshift=-8,
                                 showarrow=False, font=dict(color=colorTextoSuave, size=11))
            for nombreSerie, serie in tablaV3.groupby("serie", sort=False):
                formato = serie["formato"].iloc[0]
                color = coloresFormato[formato]
                figV3.add_trace(go.Scatter(
                    x=serie["anio"], y=serie["indice"], name=nombreSerie, mode="lines+markers",
                    line=dict(color=color, width=2.5), marker=dict(size=8, line=dict(color="white", width=1)),
                    customdata=serie["valor"],
                    hovertemplate=f"<b>{nombreSerie}</b><br>%{{x}}: índice %{{y:.1f}}<br>Valor: %{{customdata:,.0f}}<extra></extra>",
                ))
                ultimo = serie.dropna(subset=["indice"]).iloc[-1]
                etiqueta = {"Streaming": "Streams", "Vinilo": "Vinilo", "CD": "CD"}[formato]
                figV3.add_annotation(x=ultimo["anio"], y=ultimo["indice"], text=f"{etiqueta} · {ultimo['indice']:.1f}",
                                     xanchor="left", xshift=8, showarrow=False, font=dict(color=color, size=12))
            figV3.update_layout(
                height=altoFila2, yaxis_title=None,
                xaxis=dict(tickvals=list(range(periodoV3[0], periodoV3[1] + 1)), showgrid=False,
                           range=[periodoV3[0] - 0.2, periodoV3[1] + 1.1]),
            )
            st.plotly_chart(figV3, config=configGrafica)
        aviso("Spotify: 2017–2021. Discogs: hasta 2025. Sin doble eje: todo se compara contra su primer año.")

    st.write("")

    # ---------- Fila 3 ----------
    columnaV4, columnaV5, columnaV6 = st.columns([1.45, 1.05, 1.05])

    with columnaV4, st.container(key="tarjetaV4"):
        tablaV4, periodoDiscogsV4, periodoSpotifyV4 = calculo("tablaMapa", anioInicio, anioFin, paises)
        encabezado("Mapa: ediciones en vinilo y volumen de streaming",
                   f"Coropleta (Discogs {datos.textoPeriodo(periodoDiscogsV4)}) + burbujas "
                   f"(Spotify {datos.textoPeriodo(periodoSpotifyV4)}) · elige países en la barra lateral para filtrar")
        if tablaV4.empty:
            st.info("No hay datos para el mapa con estos filtros.")
        else:
            nombreMostrado = tablaV4["nombre_geo"].map(datos.enEspanol)
            textoHover = ("<b>" + nombreMostrado + "</b><br>Ediciones en vinilo: "
                          + tablaV4["n_ediciones"].map(lambda v: "sin datos" if pd.isna(v) else f"{v:,.0f}")
                          + "<br>Streams Top 200: "
                          + tablaV4["streams_top200"].map(lambda v: "sin datos" if pd.isna(v) else numeroCorto(v)))
            tablaV4 = tablaV4.assign(texto=textoHover)
            figV4 = go.Figure()
            conVinilo = tablaV4[tablaV4["n_ediciones"] > 0]
            conStreams = tablaV4[tablaV4["streams_top200"] > 0]
            if not conVinilo.empty:
                leyendaRampa(conVinilo["n_ediciones"].min(), conVinilo["n_ediciones"].max(), "ediciones vinilo",
                             conBurbuja=not conStreams.empty)
                figV4.add_trace(go.Choropleth(
                    locations=conVinilo["iso3"], locationmode="ISO-3", z=np.log10(conVinilo["n_ediciones"]),
                    colorscale=escalaMagnitud, marker_line_color="white", marker_line_width=0.4, showscale=False,
                    text=conVinilo["texto"], hovertemplate="%{text}<extra></extra>", name="Ediciones vinilo",
                ))
            if not conStreams.empty:
                tamanio = np.sqrt(conStreams["streams_top200"]) / np.sqrt(conStreams["streams_top200"].max()) * 32 + 4
                figV4.add_trace(go.Scattergeo(
                    lat=conStreams["lat"], lon=conStreams["lon"], mode="markers", name="Streams top-200",
                    marker=dict(size=tamanio, color=coloresFormato["Streaming"], opacity=0.55, line=dict(color="white", width=1)),
                    text=conStreams["texto"], hovertemplate="%{text}<extra></extra>",
                ))
            figV4.update_geos(projection_type="natural earth", showframe=False, showcoastlines=False,
                              showcountries=True, countrycolor="white", showland=True, landcolor=colorTierra,
                              lataxis_range=[-56, 84], bgcolor="white")
            figV4.update_layout(height=altoFila3, margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
            st.plotly_chart(figV4, config=configGrafica)
        aviso("Burbujas: área proporcional a los streams. Las ediciones multinacionales no salen en el mapa.")

    with columnaV5, st.container(key="tarjetaV5"):
        tablaV5, periodoV5 = calculo("tablaCalorVinilo", anioInicio, anioFin, paises)
        cuales = "países elegidos" if paises else "10 países con más ediciones"
        encabezado("Mapa de calor: vinilo por país y año",
                   f"País × año · Discogs · {cuales} · {datos.textoPeriodo(periodoV5)}")
        if tablaV5.empty:
            st.info("No hay ediciones en vinilo para este periodo (cobertura 2000–2025).")
        else:
            valores = tablaV5.where(tablaV5 > 0)
            leyendaRampa(np.nanmin(valores.values), np.nanmax(valores.values), "ediciones")
            figV5 = go.Figure(go.Heatmap(
                z=np.log10(valores.values), x=tablaV5.columns, y=[datos.enEspanol(p) for p in tablaV5.index],
                customdata=tablaV5.values, colorscale=escalaMagnitud, xgap=2, ygap=2, showscale=False,
                hovertemplate="%{y}, %{x}<br>Ediciones en vinilo: %{customdata:,.0f}<extra></extra>",
            ))
            figV5.update_layout(height=altoFila3, margin=dict(t=10),
                                yaxis=dict(autorange="reversed", showgrid=False, dtick=1, automargin=True),
                                xaxis=dict(showgrid=False, dtick=5, tickangle=0))
            st.plotly_chart(figV5, config=configGrafica)
        aviso("Escala logarítmica. Celdas vacías = sin ediciones.")

    with columnaV6, st.container(key="tarjetaV6"):
        tablaV6, periodoV6 = calculo("tablaCuotaFisica", anioInicio, anioFin, paises, formatos)
        encabezado("Mezcla de formatos físicos editados",
                   f"Barras 100 % · Discogs · {datos.textoPeriodo(periodoV6)}")
        if tablaV6.empty:
            st.info("No hay ediciones físicas para este periodo o estos formatos (cobertura 2000–2025).")
        else:
            figV6 = go.Figure()
            for formato in [f for f in datos.formatosFisicos if f in tablaV6["grupo_formato"].unique()]:
                serie = tablaV6[tablaV6["grupo_formato"] == formato]
                figV6.add_trace(go.Bar(
                    x=serie["anio"], y=serie["cuota_pct"], name=formato, marker_color=coloresFormato[formato],
                    customdata=serie["n_ediciones"],
                    hovertemplate=f"{formato}: %{{y:.1f}} % (%{{customdata:,.0f}} ediciones)<extra></extra>",
                ))
            figV6.update_layout(
                barmode="stack", bargap=0.12, height=altoFila3, hovermode="x unified",
                yaxis=dict(range=[0, 100], tickvals=[0, 50, 100], ticktext=["0 %", "50 %", "100 %"], showgrid=False),
                xaxis=dict(dtick=5, showgrid=False), legend=dict(traceorder="normal"),
            )
            st.plotly_chart(figV6, config=configGrafica)
        aviso("Solo formatos físicos. Discogs mide ediciones publicadas, no unidades vendidas.")

    st.write("")

    # ---------- Fila 4: burbujas y monitor en vivo ----------
    columnaBurbujas, columnaVivo = st.columns([3, 2])

    with columnaBurbujas, st.container(key="tarjetaBurbujas"):
        tablaB, periodoB, spearmanB = calculo("tablaBurbujas", anioInicio, anioFin, paises)
        textoRho = f" · Spearman ρ = {spearmanB:.2f} ({len(tablaB)} países)" if spearmanB is not None else ""
        encabezado("¿Dónde más se escucha, más vinilo se publica?",
                   f"Burbujas por país · Spotify + Discogs · {datos.textoPeriodo(periodoB)}{textoRho}")
        if tablaB.empty:
            st.info("No hay países con streams y vinilo en este periodo (cobertura 2017–2021).")
        else:
            tablaB = tablaB.assign(nombre=tablaB["nombre_geo"].map(datos.enEspanol))
            leyendaRampa(0, 100, "% de vinilo en sus ediciones físicas (color) · tamaño = ediciones físicas")
            tamanioB = np.sqrt(tablaB["ediciones_fisicas"]) / np.sqrt(tablaB["ediciones_fisicas"].max()) * 46 + 6
            etiquetados = (set(tablaB.nlargest(8, "streams_top200")["nombre_geo"])
                           | set(tablaB.nlargest(4, "ediciones_vinilo")["nombre_geo"]))
            mediana = tablaB["vinilo_por_mil_millones"].median()
            limitesX = [tablaB["streams_top200"].min() * 0.7, tablaB["streams_top200"].max() * 1.4]
            figB = go.Figure()
            figB.add_trace(go.Scatter(  # línea de la proporción típica (mediana de vinilo por streams)
                x=limitesX, y=[x / 1e9 * mediana for x in limitesX], mode="lines", hoverinfo="skip",
                line=dict(color="#b5b3ab", dash="dot", width=1.5), name="Proporción típica",
            ))
            figB.add_trace(go.Scatter(
                x=tablaB["streams_top200"], y=tablaB["ediciones_vinilo"], mode="markers+text",
                text=[n if g in etiquetados else "" for n, g in zip(tablaB["nombre"], tablaB["nombre_geo"])],
                textposition="top center", textfont=dict(size=11, color=colorTexto),
                marker=dict(size=tamanioB, color=tablaB["cuota_vinilo_pct"], colorscale=escalaMagnitud,
                            cmin=0, cmax=100, opacity=0.8, line=dict(color="white", width=1)),
                customdata=np.stack([tablaB["nombre"], tablaB["ediciones_fisicas"], tablaB["cuota_vinilo_pct"],
                                     tablaB["vinilo_por_mil_millones"]], axis=-1),
                hovertemplate=("<b>%{customdata[0]}</b><br>Streams Top 200: %{x:,.0f}<br>Ediciones en vinilo: %{y:,.0f}"
                               "<br>Ediciones físicas: %{customdata[1]:,.0f}<br>Vinilo en lo físico: %{customdata[2]:.0f} %"
                               "<br>Vinilo por cada mil M de streams: %{customdata[3]:,.0f}<extra></extra>"),
                name="Países",
            ))
            figB.add_annotation(x=np.log10(limitesX[0]), y=np.log10(limitesX[0] / 1e9 * mediana),
                                text="proporción típica", showarrow=False, xanchor="left", yshift=-12,
                                font=dict(color=colorTextoSuave, size=11))
            figB.update_layout(
                height=altoFila3, showlegend=False, margin=dict(t=10),
                xaxis=dict(type="log", dtick=1, title="Streams del Top 200 (escala log)"),
                yaxis=dict(type="log", dtick=1, title="Ediciones en vinilo (escala log)"),
            )
            st.plotly_chart(figB, config=configGrafica)
        aviso("Arriba de la línea punteada: publica más vinilo de lo típico para lo que escucha. "
              "Abajo: mucho streaming y poco vinilo, un posible mercado por probar.")

    with columnaVivo, st.container(key="tarjetaVivo"):
        encabezado("Monitor en vivo: streams por minuto",
                   f"Flujo simulado · Top 200 global · se actualiza solo cada {intervaloVivo} s")
        pausado = st.toggle("Pausar actualización", key="pausaVivo")
        st.fragment(run_every=None if pausado else intervaloVivo)(monitorEnVivo)()

    # ---------- Tablas y descarga ----------
    st.write("")
    with st.expander("Vista de tabla y descarga CSV"):
        tablasDescarga = {
            "Ingresos RIAA": tablaV2.drop(columns=["ingresos_milesm"], errors="ignore"),
            "Índice": tablaV3,
            "Mapa": tablaV4.drop(columns=["texto"], errors="ignore"),
            "Vinilo por país": tablaV5.rename(columns=str).reset_index() if not tablaV5.empty else tablaV5,
            "Formatos físicos": tablaV6,
        }
        pestanias = st.tabs(list(tablasDescarga))
        for pestania, (nombreTabla, tabla) in zip(pestanias, tablasDescarga.items()):
            with pestania:
                if tabla.empty:
                    st.write("Sin datos con los filtros actuales.")
                    continue
                st.dataframe(tabla, hide_index=True)
                nombreArchivo = nombreTabla.lower().replace(" ", "_") + ".csv"
                st.download_button("Descargar CSV", tabla.to_csv(index=False).encode("utf-8-sig"),
                                   file_name=nombreArchivo, mime="text/csv", key=f"descarga_{nombreArchivo}")

# ---------- La historia ----------
if vista == "La historia":
    with st.container(key="tarjetaHistoria"):
        st.markdown(historiaTexto)

# ---------- Método y ética ----------
if vista == "Método y ética":
    with st.container(key="tarjetaEtica"):
        st.markdown(eticaTexto)
        st.markdown("#### Indicadores de negocio que monitorea el tablero")
        st.dataframe(pd.DataFrame(kpisNegocio, columns=["Indicador", "Cómo se calcula", "Qué decisión apoya"]),
                     hide_index=True)

# ---------- Pie ----------
st.caption("Fuentes: RIAA U.S. Sales Database · Discogs Data Dumps (CC0) · Spotify Charts (Kaggle). "
           "Discogs mide ediciones publicadas, no unidades vendidas. Los streams son la suma del Top 200 de cada país.")
