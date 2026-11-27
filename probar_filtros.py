"""Corre app.py sin navegador con varias combinaciones de filtros y avisa si alguna falla."""
from streamlit.testing.v1 import AppTest

casos = {
    "por defecto": {},
    "un solo año (2019)": {"periodo": (2019, 2019)},
    "antes de RIAA (1960-1965)": {"periodo": (1960, 1965)},
    "después de Spotify (2023-2025)": {"periodo": (2023, 2025)},
    "solo Vinilo": {"formatos": ["Vinilo"]},
    "sin formatos": {"formatos": []},
    "solo Streaming": {"formatos": ["Streaming"]},
    "México": {"paises": ["Mexico"]},
    "Japón y Alemania, 2017-2021": {"paises": ["Japan", "Germany"], "periodo": (2017, 2021)},
    "país sin Spotify (Afganistán)": {"paises": ["Afghanistan"]},
    "nominal": {"medida": "Nominal"},
}

fallas = 0
for nombreCaso, filtros in casos.items():
    prueba = AppTest.from_file("app.py", default_timeout=60).run()
    for clave, valor in filtros.items():
        prueba.session_state[clave] = valor
    prueba.run()
    errores = [e.value for e in prueba.exception]
    metricas = [m.value[m.value.find('class="valor">') + 14:].split("<")[0]
                for m in prueba.markdown if 'class="kpi"' in m.value]
    fallas += bool(errores)
    print(f"{'FALLA' if errores else 'ok   '} {nombreCaso:32s} KPI={metricas}")
    for error in errores:
        print("     ", error)
print("Sin fallas." if not fallas else f"{fallas} caso(s) con error.")
