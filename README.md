# Del streaming al vinilo

Tablero web sobre cómo conviven hoy los formatos de la música. Cruza tres fuentes:

- Ingresos por formato en EE.UU. (RIAA, 1973–2019)
- Ediciones publicadas en todo el mundo (Discogs, 1960–2025)
- Streams del Top 200 de Spotify por país (2017–2021)

Pregunta central: ¿el regreso del formato físico ocurre junto con el streaming o en su contra?

Tablero en línea: https://erick-msd.github.io/Tablero-de-Musica/

Proyecto de la materia Visualización de datos masivos, Universidad Tecmilenio.
Alumno: Erick Mauricio Santiago Díaz. Profesor: Alfonso Aguirre Limón.

## Qué muestra

- Cuatro indicadores con su minigráfica: porcentaje de ingresos por streaming, ingresos por vinilo, ediciones en vinilo y streams del Top 200. Cada tarjeta dice qué año usa, porque cada fuente cubre años distintos.
- Ingresos de EE.UU. por formato (área apilada), con el pico del CD y la era de las descargas marcados.
- ¿Crecen juntos? Índice 2017 = 100 de streams, ediciones en vinilo y ediciones en CD.
- Mapa con el vinilo publicado por país (color) y los streams (burbujas).
- Mapa de calor del vinilo por país y año.
- Mezcla de las ediciones físicas por formato (barras 100 %).
- Gráfico de burbujas por país: streams contra ediciones en vinilo, tamaño según las ediciones físicas y color según el peso del vinilo. Muestra la correlación de Spearman (0.62 con 67 países en 2017–2021).
- Monitor en vivo: streams por minuto simulados que se actualizan solos cada 3 segundos.
- Vista de tabla de cada gráfica con descarga en CSV.

Además del tablero hay dos vistas más:

- **La historia:** el problema, los hallazgos con su gráfica de apoyo y la recomendación de negocio.
- **Método y ética:** declaración de transparencia (agregación, muestreo y sesgos) y los indicadores de negocio que monitorea el tablero.

## Monitor en vivo (flujo simulado)

El monitor imita los streams por minuto del Top 200 global a partir del promedio real de 2021, con un ciclo diario, ruido y estrenos ocasionales. Tiene dos modos:

1. **Con `simulador.py`** (en local): el script agrega una lectura nueva a `data/flujo_en_vivo.csv` cada 3 segundos y el tablero lee ese archivo.

   ```powershell
   python simulador.py
   ```

   Déjalo corriendo en otra terminal mientras corre `streamlit run app.py`. Se detiene con Ctrl+C.
2. **Sin simulador** (por ejemplo, en GitHub Pages): el tablero genera las lecturas por su cuenta.

Debajo de la gráfica se indica qué fuente se está usando. El botón "Pausar actualización" detiene el refresco.

Filtros (barra lateral): periodo, país, formato y tipo de valor (ajustado por inflación o nominal, solo para RIAA).
Sin países elegidos se usan todas las ediciones de Discogs (también las multinacionales) y el Top 200 global de Spotify. Con países elegidos se suman solo esos.

Cada formato tiene siempre el mismo color en todas las gráficas.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `app.py` | El tablero en Streamlit. Es el mismo para GitHub Pages y para correrlo en local. |
| `datos.py` | Carga de los CSV y cálculos (solo pandas y numpy). |
| `flujo.py` | Generador del flujo simulado para el monitor en vivo. |
| `simulador.py` | Solo en local: escribe una lectura nueva en `data/flujo_en_vivo.csv` cada pocos segundos. |
| `narrativa.py` | Textos de la historia, la declaración ética y los KPIs de negocio. |
| `data/` | Tablas agregadas que salen del cuaderno AEV (menos de 1 MB en total). |
| `index.html` | Página para GitHub Pages: corre el tablero en el navegador con stlite. |
| `.nojekyll` | Hace que GitHub Pages sirva la carpeta `.streamlit` tal cual. |
| `.streamlit/config.toml` | Colores del tema. |
| `preparar_datos.py` | Solo en local: copia las tablas de `D:\musica\salidas\tablas_tablero` a `data/` y valida columnas. |
| `validar.py` | Compara las cifras del tablero con los hallazgos del cuaderno. |
| `probar_filtros.py` | Corre el tablero sin navegador con varias combinaciones de filtros. |

## Publicarlo en GitHub Pages

GitHub Pages solo sirve archivos estáticos. Por eso el tablero usa stlite, que corre Streamlit dentro del navegador con WebAssembly; no hace falta servidor.

1. Sube todos los archivos al repositorio (incluidos `data/`, `.streamlit/` y `.nojekyll`).
2. En GitHub, entra al repositorio y ve a Settings, Pages.
3. En Build and deployment, Source: Deploy from a branch.
4. Branch: `main`, carpeta `/ (root)`, y Save.
5. Espera uno o dos minutos. El link aparece arriba en esa misma página: https://erick-msd.github.io/Tablero-de-Musica/

La primera carga tarda entre 30 y 60 segundos porque el navegador descarga Python, pandas y plotly. Las siguientes son más rápidas porque quedan en caché.

Cada vez que hagas push a `main`, GitHub Pages se actualiza solo.

## Correrlo en local (Windows)

Todo va en `D:` para no llenar `C:`. En PowerShell:

```powershell
$env:PIP_CACHE_DIR = "D:\musica\pip-cache"
$env:TEMP = "D:\musica\tmp"
$env:TMP = "D:\musica\tmp"
python -m venv D:\musica\venv-tablero
D:\musica\venv-tablero\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Se abre en http://localhost:8501.

Para probar la versión de GitHub Pages en local, no abras `index.html` con doble clic; sírvelo así y entra a http://localhost:8000:

```powershell
python -m http.server 8000
```

Si vuelves a correr el cuaderno AEV y cambian las tablas:

```powershell
python preparar_datos.py
python validar.py
```

`validar.py` debe terminar con "Todo coincide." (streaming 79.5 % en 2019, pico del CD en 1999, índice 2021 de 127.2 / 120.3 / 63.6, vinilo arriba del CD en Discogs desde 2020).

## Opción con servidor: Render

Si se quiere una versión con servidor (carga más rápida, pero se duerme sin visitas):

1. En Render: New, Web Service, conecta este repositorio y elige la instancia Free.
2. Build command: `pip install -r requirements.txt`
3. Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
4. En Environment agrega `PYTHON_VERSION` = `3.13.5`.

El plan gratis se duerme después de 15 minutos sin visitas y tarda cerca de un minuto en despertar.

## Limitaciones

- RIAA solo cubre EE.UU. y llega a 2019, así que el filtro de país no aplica a esas gráficas.
- Discogs mide ediciones publicadas, no unidades vendidas. 2026 se quitó porque viene incompleto.
- Los streams son la suma del Top 200 diario de cada país; Spotify solo tiene 2017–2021.
- Las ediciones "Multinacional / desconocido" (cerca del 10 %) cuentan en los totales, pero no aparecen en el mapa.
- Los países se eligen desde la barra lateral; el clic sobre el mapa no filtra el tablero.

## Trabajo futuro

- Agregar los datos de RIAA de 2020 a 2025.
- Sumar datos de Spotify posteriores a 2021.

## Fuentes

RIAA U.S. Sales Database, Discogs Data Dumps (CC0) y Spotify Charts (Kaggle).
