"""Textos de las pestañas "La historia" y "Método y ética". Las cifras salen de validar.py y del cuaderno AEV."""

historiaTexto = """
### 1. El problema

Una disquera, una tienda de discos o un artista independiente tiene que decidir en qué formato y en qué países
sacar un lanzamiento. El streaming se quedó con casi todo el dinero, pero el vinilo volvió a las tiendas.
La pregunta es si el regreso del formato físico va **junto con el streaming o en su contra**.

### 2. Lo que muestran los datos

**El streaming ganó y el CD se desplomó.** En EE.UU. el streaming ya era el 79.5 % de los ingresos en 2019.
El CD llegó a su máximo de ingresos en 1999 y a su máximo de ediciones publicadas en 2006; desde ahí no ha parado de caer.
*Dónde verlo: tarjeta de streaming y gráfica de ingresos por formato.*

**El vinilo regresó al mismo tiempo que el streaming.** Los ingresos por vinilo tocaron fondo en 2006 y para 2019
habían crecido 1,453.7 %. En Discogs, el vinilo tocó fondo en 2009 y desde 2020 se publican más ediciones en
vinilo que en CD. *Dónde verlo: tarjeta de ingresos por vinilo y barras de formatos físicos.*

**Crecen juntos, no uno a costa del otro.** Con 2017 como base 100, en 2021 los streams llegaron a 127.2 y las
ediciones en vinilo a 120.3, mientras el CD bajó a 63.6. *Dónde verlo: gráfica "¿Crecen juntos?".*

**Los países que más escuchan son los que más vinilo publican.** Entre 67 países, la correlación de Spearman entre
streams y ediciones en vinilo (2017–2021) es de 0.62. Hay excepciones claras: EE.UU., Reino Unido y Alemania publican
mucho vinilo para lo que escuchan, mientras Brasil, México, Argentina y Chile están entre los que más escuchan
pero publican muy poco vinilo. *Dónde verlo: gráfico de burbujas y mapa.*

**No todo lo físico regresa.** Entre 2021 y 2025 el vinilo es más de la mitad de las ediciones físicas en EE.UU.,
Reino Unido, Alemania, Países Bajos o Australia. Japón es la excepción: ahí el CD sigue siendo el 70 % de lo físico.
*Dónde verlo: mapa de calor y barras de formatos físicos, filtrando por país.*

### 3. Recomendación

1. **Lanzar primero en streaming** y usar los streams por país como señal de dónde hay público.
2. **Acompañar con vinilo, no con CD,** en los mercados donde el vinilo ya es la mayoría de lo físico
   (EE.UU., Reino Unido, Alemania, Países Bajos). Son mercados probados.
3. **Probar tiradas cortas de vinilo en América Latina** (México, Brasil, Argentina, Chile): mucho streaming y poca
   oferta de vinilo. Es una oportunidad, pero hay que validarla con ventas reales antes de invertir fuerte.
4. **Dejar el CD solo para mercados donde sigue vivo,** como Japón, o para nichos específicos.
5. **Vigilar el lanzamiento en vivo** con el monitor de streams por minuto para decidir reimpresiones rápido.
"""

eticaTexto = """
### Declaración de transparencia

**De dónde salen los datos.** Tres fuentes públicas de Kaggle: RIAA U.S. Sales Database (ingresos en EE.UU.,
1973–2019), Discogs Data Dumps de septiembre de 2026 (19.4 millones de ediciones, licencia CC0) y Spotify Charts
(26.2 millones de filas del Top 200 y Viral 50, 2017–2021). No se usa ningún dato personal: todo está agregado
por año, país y formato.

**Cómo se procesaron.** Los datos crudos (más de 8 GB) se limpiaron en Python con pandas y PySpark y se resumieron en
tablas pequeñas. Se quitaron 2.8 millones de ediciones sin año válido, 1,657 filas de RIAA sin valor y la lista
Viral 50 de Spotify. Los valores de RIAA se muestran ajustados por inflación por defecto.

**Muestreo.** El tablero usa los datos completos, no una muestra. Para comprobar que un análisis más ligero sería
confiable, se probó una muestra del 1 % de Discogs: reproduce la cuota del vinilo con un error promedio de 0.64 puntos.

**Sesgos que hay que tener en cuenta.**

- *Discogs mide ediciones publicadas, no ventas.* Una edición de 300 copias pesa lo mismo que una de un millón.
- *Discogs lo llena una comunidad de coleccionistas,* con más usuarios en EE.UU. y Europa. Los países con menos
  usuarios, como varios de América Latina, África o Asia, pueden aparecer con menos ediciones de las que tienen.
- *Cerca del 10 % de las ediciones no tiene país* ("Multinacional / desconocido"). Cuentan en los totales, no en el mapa.
- *Spotify solo es una plataforma* y el Top 200 favorece a los artistas más populares; no representa todo el consumo.
  Spotify no opera en todos los países (por ejemplo, China), así que esos países no aparecen.
- *RIAA solo cubre EE.UU. y llega a 2019.* No se puede generalizar al mundo ni a los años de la pandemia.
- *Correlación no es causa.* Que los países con más streaming publiquen más vinilo no prueba que uno cause el otro;
  los dos pueden depender del tamaño del mercado o del ingreso de la gente.

**Flujo en vivo.** El monitor de streams por minuto usa datos simulados, generados a partir del promedio real de
2021. Sirve para mostrar cómo se vigilaría un lanzamiento, no para tomar decisiones con esas cifras.
"""

# Indicador, cálculo y decisión que apoya
kpisNegocio = [
    ("Participación del streaming en ingresos (%)", "Ingresos por streaming / ingresos totales (RIAA)",
     "Cuánto presupuesto dar a lo digital frente a lo físico"),
    ("Ingresos por vinilo (US$ M) y años al alza", "Suma de LP/EP y sencillos de vinilo (RIAA)",
     "Si el negocio del vinilo sigue creciendo o ya se estancó"),
    ("Ediciones en vinilo publicadas (variación %)", "Conteo de ediciones en vinilo por año y país (Discogs)",
     "Cuánta competencia hay en el anaquel de vinilo de cada país"),
    ("Streams del Top 200 por país", "Suma de streams diarios del Top 200 (Spotify)",
     "Dónde está el público más grande para un lanzamiento"),
    ("Cuota del vinilo en lo físico (%)", "Ediciones en vinilo / ediciones físicas (Discogs)",
     "Qué formato físico editar en cada país: vinilo o CD"),
    ("Vinilo por cada mil millones de streams", "Ediciones en vinilo / (streams / 1,000 millones)",
     "Mercados con mucho público y poca oferta de vinilo (oportunidad)"),
    ("Streams por minuto en vivo (simulado)", "Lecturas del flujo cada 3 segundos y proyección del día",
     "Reaccionar rápido el día del lanzamiento: reimpresiones y promoción"),
]
