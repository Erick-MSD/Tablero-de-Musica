"""Carga de tablas y cálculos del tablero. Solo pandas y numpy, para que corra igual en Render y en stlite."""
from pathlib import Path

import numpy as np
import pandas as pd

# Orden fijo de los grupos de formato (de abajo arriba en las gráficas apiladas)
ordenFormatos = ["Vinilo", "CD", "Cassette", "Video", "Otros físicos", "Descarga digital", "Streaming", "Otros ingresos"]
formatosFisicos = ["Vinilo", "CD", "Cassette", "Video", "Otros físicos"]

# Cobertura de cada fuente
aniosRiaa = (1973, 2019)
aniosDiscogs = (1960, 2025)
aniosSpotify = (2017, 2021)

nombreGlobal = "Global"
nombreMultinacional = "Multinacional / desconocido"

# Nombre en español para mostrar (los datos usan el nombre en inglés)
nombresEspanol = {
    "Afghanistan": "Afganistán", "Angola": "Angola", "Albania": "Albania", "United Arab Emirates": "Emiratos Árabes Unidos",
    "Argentina": "Argentina", "Armenia": "Armenia", "French Southern and Antarctic Lands": "Tierras Australes Francesas",
    "Australia": "Australia", "Austria": "Austria", "Azerbaijan": "Azerbaiyán", "Burundi": "Burundi", "Belgium": "Bélgica",
    "Benin": "Benín", "Burkina Faso": "Burkina Faso", "Bangladesh": "Bangladés", "Bulgaria": "Bulgaria",
    "The Bahamas": "Bahamas", "Bosnia and Herzegovina": "Bosnia y Herzegovina", "Belarus": "Bielorrusia", "Belize": "Belice",
    "Bolivia": "Bolivia", "Brazil": "Brasil", "Brunei": "Brunéi", "Bhutan": "Bután", "Botswana": "Botsuana",
    "Central African Republic": "República Centroafricana", "Canada": "Canadá", "Switzerland": "Suiza", "Chile": "Chile",
    "China": "China", "Ivory Coast": "Costa de Marfil", "Cameroon": "Camerún",
    "Democratic Republic of the Congo": "R. D. del Congo", "Republic of the Congo": "República del Congo",
    "Colombia": "Colombia", "Costa Rica": "Costa Rica", "Cuba": "Cuba", "Northern Cyprus": "Chipre del Norte",
    "Cyprus": "Chipre", "Czech Republic": "Chequia", "Germany": "Alemania", "Djibouti": "Yibuti", "Denmark": "Dinamarca",
    "Dominican Republic": "República Dominicana", "Algeria": "Argelia", "Ecuador": "Ecuador", "Egypt": "Egipto",
    "Eritrea": "Eritrea", "Spain": "España", "Estonia": "Estonia", "Ethiopia": "Etiopía", "Finland": "Finlandia",
    "Fiji": "Fiyi", "Falkland Islands": "Islas Malvinas", "France": "Francia", "Gabon": "Gabón",
    "United Kingdom": "Reino Unido", "Georgia": "Georgia", "Ghana": "Ghana", "Guinea": "Guinea", "Gambia": "Gambia",
    "Guinea Bissau": "Guinea-Bisáu", "Equatorial Guinea": "Guinea Ecuatorial", "Greece": "Grecia",
    "Greenland": "Groenlandia", "Guatemala": "Guatemala", "Guyana": "Guyana", "Honduras": "Honduras",
    "Croatia": "Croacia", "Haiti": "Haití", "Hungary": "Hungría", "Indonesia": "Indonesia", "India": "India",
    "Ireland": "Irlanda", "Iran": "Irán", "Iraq": "Irak", "Iceland": "Islandia", "Israel": "Israel", "Italy": "Italia",
    "Jamaica": "Jamaica", "Jordan": "Jordania", "Japan": "Japón", "Kazakhstan": "Kazajistán", "Kenya": "Kenia",
    "Kyrgyzstan": "Kirguistán", "Cambodia": "Camboya", "South Korea": "Corea del Sur", "Kosovo": "Kosovo",
    "Kuwait": "Kuwait", "Laos": "Laos", "Lebanon": "Líbano", "Liberia": "Liberia", "Libya": "Libia",
    "Sri Lanka": "Sri Lanka", "Lesotho": "Lesoto", "Lithuania": "Lituania", "Luxembourg": "Luxemburgo",
    "Latvia": "Letonia", "Morocco": "Marruecos", "Moldova": "Moldavia", "Madagascar": "Madagascar", "Mexico": "México",
    "Macedonia": "Macedonia del Norte", "Mali": "Malí", "Myanmar": "Myanmar", "Montenegro": "Montenegro",
    "Mongolia": "Mongolia", "Mozambique": "Mozambique", "Mauritania": "Mauritania", "Malawi": "Malaui",
    "Malaysia": "Malasia", "Namibia": "Namibia", "New Caledonia": "Nueva Caledonia", "Niger": "Níger",
    "Nigeria": "Nigeria", "Nicaragua": "Nicaragua", "Netherlands": "Países Bajos", "Norway": "Noruega",
    "Nepal": "Nepal", "New Zealand": "Nueva Zelanda", "Oman": "Omán", "Pakistan": "Pakistán", "Panama": "Panamá",
    "Peru": "Perú", "Philippines": "Filipinas", "Papua New Guinea": "Papúa Nueva Guinea", "Poland": "Polonia",
    "Puerto Rico": "Puerto Rico", "North Korea": "Corea del Norte", "Portugal": "Portugal", "Paraguay": "Paraguay",
    "Qatar": "Catar", "Romania": "Rumania", "Russia": "Rusia", "Rwanda": "Ruanda", "Western Sahara": "Sahara Occidental",
    "Saudi Arabia": "Arabia Saudita", "Sudan": "Sudán", "South Sudan": "Sudán del Sur", "Senegal": "Senegal",
    "Solomon Islands": "Islas Salomón", "Sierra Leone": "Sierra Leona", "El Salvador": "El Salvador",
    "Somaliland": "Somalilandia", "Somalia": "Somalia", "Republic of Serbia": "Serbia", "Suriname": "Surinam",
    "Slovakia": "Eslovaquia", "Slovenia": "Eslovenia", "Sweden": "Suecia", "Swaziland": "Esuatini", "Syria": "Siria",
    "Chad": "Chad", "Togo": "Togo", "Thailand": "Tailandia", "Tajikistan": "Tayikistán", "Turkmenistan": "Turkmenistán",
    "East Timor": "Timor Oriental", "Trinidad and Tobago": "Trinidad y Tobago", "Tunisia": "Túnez", "Turkey": "Turquía",
    "Taiwan": "Taiwán", "United Republic of Tanzania": "Tanzania", "Uganda": "Uganda", "Ukraine": "Ucrania",
    "Uruguay": "Uruguay", "United States of America": "EE.UU.", "Uzbekistan": "Uzbekistán", "Venezuela": "Venezuela",
    "Vietnam": "Vietnam", "Vanuatu": "Vanuatu", "West Bank": "Cisjordania", "Yemen": "Yemen",
    "South Africa": "Sudáfrica", "Zambia": "Zambia", "Zimbabwe": "Zimbabue", "Singapore": "Singapur",
    "Hong Kong": "Hong Kong", "Andorra": "Andorra", "Malta": "Malta", "Monaco": "Mónaco", "Bahrain": "Baréin",
    "Barbados": "Barbados", "Mauritius": "Mauricio", "Liechtenstein": "Liechtenstein", "Antarctica": "Antártida",
}


def enEspanol(nombre):
    """Nombre del país en español; si no está en la lista, se deja igual."""
    return nombresEspanol.get(nombre, nombre)


def cargarTablas(carpetaDatos=None):
    """Lee los CSV de data/ y regresa un diccionario de DataFrames."""
    carpetaDatos = Path(carpetaDatos) if carpetaDatos else Path(__file__).resolve().parent / "data"
    archivos = {
        "riaa": "fact_ingresos_riaa.csv",
        "ediciones": "agg_ediciones_pais_anio_formato.csv",
        "streams": "agg_streams_pais_anio.csv",
        "paises": "dim_pais.csv",
    }
    tablas = {clave: pd.read_csv(carpetaDatos / nombre, encoding="utf-8") for clave, nombre in archivos.items()}
    tablas["paises"]["es_multipais"] = tablas["paises"]["es_multipais"].astype(str).str.lower() == "true"
    return tablas


def listaPaises(tablas):
    """Países que se pueden elegir en el filtro (sin Global ni Multinacional)."""
    paises = tablas["paises"]
    return sorted(paises.loc[~paises["es_multipais"], "nombre_geo"].tolist(), key=enEspanol)


def acotar(valor, limites):
    """Lleva un año al rango [inicio, fin] de una fuente."""
    return int(min(max(valor, limites[0]), limites[1]))


def cruceAnios(anioInicio, anioFin, limites):
    """Intersección del periodo del filtro con la cobertura de una fuente. None si no se cruzan."""
    inicio, fin = max(anioInicio, limites[0]), min(anioFin, limites[1])
    return (inicio, fin) if inicio <= fin else None


def textoPeriodo(periodo):
    if periodo is None:
        return "sin años en común"
    return str(periodo[0]) if periodo[0] == periodo[1] else f"{periodo[0]}–{periodo[1]}"


# ---------- RIAA ----------

def columnaMedida(medida):
    return "valor_nominal_musd" if medida == "Nominal" else "valor_ajustado_musd"


def ingresosPorAnio(tablas, medida):
    """Ingresos RIAA por año y grupo de formato (tabla ancha, años en el índice)."""
    columna = columnaMedida(medida)
    tabla = tablas["riaa"].groupby(["anio", "grupo_formato"])[columna].sum(min_count=1).unstack()
    return tabla.reindex(columns=[f for f in ordenFormatos if f in tabla.columns])


def tablaIngresos(tablas, anioInicio, anioFin, formatos, medida):
    """Datos largos para el área apilada (V2)."""
    periodo = cruceAnios(anioInicio, anioFin, aniosRiaa)
    if periodo is None or not formatos:
        return pd.DataFrame(columns=["anio", "grupo_formato", "ingresos_musd"]), periodo
    ancha = ingresosPorAnio(tablas, medida).loc[periodo[0]:periodo[1]]
    ancha = ancha[[f for f in ordenFormatos if f in formatos and f in ancha.columns]]
    larga = ancha.reset_index().melt(id_vars="anio", var_name="grupo_formato", value_name="ingresos_musd")
    return larga.fillna({"ingresos_musd": 0}), periodo


def picoCd(tablaLarga):
    """Año con más ingresos por CD dentro de la tabla filtrada."""
    cd = tablaLarga[tablaLarga["grupo_formato"] == "CD"]
    if cd.empty or cd["ingresos_musd"].max() <= 0:
        return None
    fila = cd.loc[cd["ingresos_musd"].idxmax()]
    return int(fila["anio"]), float(fila["ingresos_musd"])


def kpiStreamingPct(tablas, anioFin, medida):
    """KPI 1: % de ingresos por streaming en EE.UU. y delta en puntos."""
    anio = acotar(anioFin, aniosRiaa)
    ancha = ingresosPorAnio(tablas, medida)
    participacion = ancha["Streaming"].fillna(0) / ancha.sum(axis=1) * 100
    valor = participacion.get(anio)
    anterior = participacion.get(anio - 1)
    delta = valor - anterior if anterior is not None else None
    return {"anio": anio, "valor": valor, "delta": delta}


def kpiIngresosVinilo(tablas, anioFin, medida):
    """KPI 2: ingresos por vinilo en EE.UU. y variación %."""
    anio = acotar(anioFin, aniosRiaa)
    vinilo = ingresosPorAnio(tablas, medida)["Vinilo"]
    return {"anio": anio, "valor": vinilo.get(anio), "delta": variacionPct(vinilo, anio)}


def variacionPct(serie, anio):
    """% de cambio contra el año anterior. None si no hay base."""
    actual, anterior = serie.get(anio), serie.get(anio - 1)
    if actual is None or anterior is None or pd.isna(anterior) or anterior == 0:
        return None
    return (actual / anterior - 1) * 100


# ---------- Discogs ----------

def edicionesFiltradas(tablas, paises):
    """Sin países elegidos se usa todo (incluye Multinacional); con países, solo esos."""
    ediciones = tablas["ediciones"]
    if paises:
        return ediciones[ediciones["nombre_geo"].isin(paises)]
    return ediciones


def serieEdiciones(tablas, paises, formato):
    """Ediciones por año de un grupo de formato."""
    ediciones = edicionesFiltradas(tablas, paises)
    return ediciones[ediciones["grupo_formato"] == formato].groupby("anio")["n_ediciones"].sum()


def kpiEdicionesVinilo(tablas, anioFin, paises):
    """KPI 3: ediciones en vinilo del año y variación %."""
    anio = acotar(anioFin, aniosDiscogs)
    serie = serieEdiciones(tablas, paises, "Vinilo")
    return {"anio": anio, "valor": serie.get(anio, 0), "delta": variacionPct(serie, anio)}


def edicionesPorFormatoAnio(tablas, paises):
    """Tabla ancha de ediciones: años × grupo de formato."""
    ediciones = edicionesFiltradas(tablas, paises)
    return ediciones.groupby(["anio", "grupo_formato"])["n_ediciones"].sum().unstack(fill_value=0)


def tablaCuotaFisica(tablas, anioInicio, anioFin, paises, formatos, limites=(2000, 2025)):
    """V6: % de cada formato físico sobre el total físico por año."""
    periodo = cruceAnios(anioInicio, anioFin, limites)
    elegidos = [f for f in formatosFisicos if f in formatos]
    if periodo is None or not elegidos:
        return pd.DataFrame(columns=["anio", "grupo_formato", "n_ediciones", "cuota_pct"]), periodo
    ediciones = edicionesFiltradas(tablas, paises)
    ediciones = ediciones[ediciones["anio"].between(*periodo) & ediciones["grupo_formato"].isin(elegidos)]
    tabla = ediciones.groupby(["anio", "grupo_formato"], as_index=False)["n_ediciones"].sum()
    tabla["cuota_pct"] = tabla["n_ediciones"] / tabla.groupby("anio")["n_ediciones"].transform("sum") * 100
    return tabla, periodo


def tablaCalorVinilo(tablas, anioInicio, anioFin, paises, cuantos=10, limites=(2000, 2025)):
    """V5: ediciones en vinilo por país (top o elegidos) y año."""
    periodo = cruceAnios(anioInicio, anioFin, limites)
    if periodo is None:
        return pd.DataFrame(), periodo
    paisesValidos = set(listaPaises(tablas))
    ediciones = tablas["ediciones"]
    vinilo = ediciones[(ediciones["grupo_formato"] == "Vinilo") & ediciones["anio"].between(*periodo)]
    vinilo = vinilo[vinilo["nombre_geo"].isin(paises if paises else paisesValidos)]
    totales = vinilo.groupby("nombre_geo")["n_ediciones"].sum().sort_values(ascending=False)
    elegidos = totales.index.tolist() if paises else totales.head(cuantos).index.tolist()
    calor = (vinilo[vinilo["nombre_geo"].isin(elegidos)]
             .pivot_table(index="nombre_geo", columns="anio", values="n_ediciones", aggfunc="sum")
             .reindex(index=elegidos, columns=range(periodo[0], periodo[1] + 1)))
    return calor, periodo


# ---------- Spotify ----------

def serieStreams(tablas, paises):
    """Sin países se usa la fila Global; con países, la suma de esos países."""
    streams = tablas["streams"]
    if paises:
        streams = streams[streams["nombre_geo"].isin(paises)]
    else:
        streams = streams[streams["nombre_geo"] == nombreGlobal]
    return streams.groupby("anio")["streams_top200"].sum()


def kpiStreams(tablas, anioFin, paises):
    """KPI 4: streams del Top 200 del año y variación %."""
    anio = acotar(anioFin, aniosSpotify)
    serie = serieStreams(tablas, paises)
    valor = serie.get(anio)
    return {"anio": anio, "valor": valor if valor else None, "delta": variacionPct(serie, anio)}


# ---------- Minigráficas de los KPI ----------

def historiaKpi(tablas, cual, anio, medida, paises, cuantosAnios=12):
    """Serie de los últimos años hasta el año del KPI, para la minigráfica."""
    if cual == "streamingPct":
        ancha = ingresosPorAnio(tablas, medida)
        serie = ancha["Streaming"].fillna(0) / ancha.sum(axis=1) * 100
    elif cual == "ingresosVinilo":
        serie = ingresosPorAnio(tablas, medida)["Vinilo"]
    elif cual == "edicionesVinilo":
        serie = serieEdiciones(tablas, paises, "Vinilo")
    else:
        serie = serieStreams(tablas, paises)
    return serie.loc[anio - cuantosAnios + 1:anio].dropna()


def aniosSeguidosAlAlza(serie, anio):
    """Cuántos años seguidos ha subido la serie hasta el año dado."""
    racha = 0
    while anio - racha - 1 in serie.index and serie[anio - racha] > serie[anio - racha - 1]:
        racha += 1
    return racha


# ---------- Cruces ----------

def tablaIndice(tablas, anioInicio, anioFin, paises, formatos):
    """V3: índice (primer año del periodo = 100) de streams, vinilo y CD."""
    periodo = cruceAnios(anioInicio, anioFin, aniosSpotify)
    columnas = ["anio", "serie", "valor", "indice"]
    if periodo is None:
        return pd.DataFrame(columns=columnas), periodo
    series = {}
    if "Streaming" in formatos:
        series["Streams Spotify"] = ("Streaming", serieStreams(tablas, paises))
    if "Vinilo" in formatos:
        series["Ediciones vinilo"] = ("Vinilo", serieEdiciones(tablas, paises, "Vinilo"))
    if "CD" in formatos:
        series["Ediciones CD"] = ("CD", serieEdiciones(tablas, paises, "CD"))
    partes = []
    for nombreSerie, (formato, serie) in series.items():
        serie = serie.reindex(range(periodo[0], periodo[1] + 1))
        base = serie.iloc[0]
        if pd.isna(base) or base == 0:
            continue  # sin base no hay índice
        partes.append(pd.DataFrame({"anio": serie.index, "serie": nombreSerie, "formato": formato,
                                    "valor": serie.values, "indice": serie.values / base * 100}))
    if not partes:
        return pd.DataFrame(columns=columnas), periodo
    return pd.concat(partes, ignore_index=True), periodo


def tablaBurbujas(tablas, anioInicio, anioFin, paises):
    """Por país: streams vs ediciones en vinilo (periodo común con Spotify), tamaño = ediciones físicas.

    Regresa la tabla, el periodo usado y la correlación de Spearman (rangos) entre streams y vinilo.
    """
    periodo = cruceAnios(anioInicio, anioFin, aniosSpotify)
    if periodo is None:
        return pd.DataFrame(), periodo, None
    paisesValidos = paises if paises else listaPaises(tablas)
    streams = tablas["streams"]
    streams = streams[streams["nombre_geo"].isin(paisesValidos) & streams["anio"].between(*periodo)]
    ediciones = tablas["ediciones"]
    ediciones = ediciones[ediciones["nombre_geo"].isin(paisesValidos) & ediciones["anio"].between(*periodo)
                          & ediciones["grupo_formato"].isin(formatosFisicos)]
    fisicas = ediciones.pivot_table(index="nombre_geo", columns="grupo_formato", values="n_ediciones",
                                    aggfunc="sum", fill_value=0)
    tabla = pd.concat([
        streams.groupby("nombre_geo")["streams_top200"].sum(),
        fisicas.get("Vinilo", pd.Series(dtype=float)).rename("ediciones_vinilo"),
        fisicas.get("CD", pd.Series(dtype=float)).rename("ediciones_cd"),
        fisicas.sum(axis=1).rename("ediciones_fisicas"),
    ], axis=1, join="inner")
    tabla = tabla[(tabla["streams_top200"] > 0) & (tabla["ediciones_vinilo"] > 0)].reset_index(names="nombre_geo")
    if tabla.empty:
        return tabla, periodo, None
    tabla["cuota_vinilo_pct"] = tabla["ediciones_vinilo"] / tabla["ediciones_fisicas"] * 100
    tabla["vinilo_por_mil_millones"] = tabla["ediciones_vinilo"] / (tabla["streams_top200"] / 1e9)
    rangos = tabla[["streams_top200", "ediciones_vinilo"]].rank()
    spearman = rangos.corr().iloc[0, 1] if len(tabla) >= 3 else None
    return tabla, periodo, spearman


def tablaMapa(tablas, anioInicio, anioFin, paises):
    """V4: ediciones en vinilo y streams por país, con iso3 y coordenadas."""
    paisesDim = tablas["paises"][~tablas["paises"]["es_multipais"]]
    if paises:
        paisesDim = paisesDim[paisesDim["nombre_geo"].isin(paises)]
    mapa = paisesDim[["nombre_geo", "iso3", "lat", "lon"]].copy()

    periodoDiscogs = cruceAnios(anioInicio, anioFin, aniosDiscogs)
    if periodoDiscogs:
        ediciones = tablas["ediciones"]
        vinilo = ediciones[(ediciones["grupo_formato"] == "Vinilo") & ediciones["anio"].between(*periodoDiscogs)]
        mapa = mapa.merge(vinilo.groupby("nombre_geo", as_index=False)["n_ediciones"].sum(), on="nombre_geo", how="left")
    else:
        mapa["n_ediciones"] = np.nan

    periodoSpotify = cruceAnios(anioInicio, anioFin, aniosSpotify)
    if periodoSpotify:
        streams = tablas["streams"]
        streams = streams[(streams["nombre_geo"] != nombreGlobal) & streams["anio"].between(*periodoSpotify)]
        mapa = mapa.merge(streams.groupby("nombre_geo", as_index=False)["streams_top200"].sum(), on="nombre_geo", how="left")
    else:
        mapa["streams_top200"] = np.nan

    mapa = mapa.dropna(subset=["n_ediciones", "streams_top200"], how="all")
    return mapa, periodoDiscogs, periodoSpotify
