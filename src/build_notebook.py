"""
Construye el notebook 01_analisis_G03.ipynb con narrativa y celdas de código.

Se ejecuta una vez para generar el archivo; luego el notebook se ejecuta con
nbconvert/nbclient para incrustar los resultados.
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
NOTEBOOKS.mkdir(parents=True, exist_ok=True)


def md(texto: str):
    return nbf.v4.new_markdown_cell(texto.strip())


def code(texto: str):
    return nbf.v4.new_code_cell(texto.strip())


celdas = []

# ---------------------------------------------------------------------------
# Portada y resumen
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
# Caso G03 — Animación y cortometrajes

## ¿Qué 15 proyectos producir y por qué canal distribuirlos?

**Proyecto EFT · Data Visualization**

| | |
|---|---|
| **Caso** | G03 — Animación y cortometrajes |
| **Audiencia objetivo** | Dirección creativa / programación |
| **Pregunta de decisión** | ¿Cómo asignar US$ 4.000.000 entre 15 proyectos y un canal de promoción, maximizando audiencia y valor cultural sin sacrificar viabilidad ni diversidad? |
| **Unidad de análisis** | Proyecto audiovisual (corto nuevo o título de catálogo) |
| **Horizonte** | 12 meses |
| **Integrantes** | Javier Cataldo y Martin Papic |
| **Fecha** | Diciembre 2026 |

> **Resumen ejecutivo.** La recomendación es producir **15 cortos nuevos** —**10 animados y 5 de acción real**— y distribuirlos por **plataforma propia**. El portafolio cuesta **US$ 3.942.488** en el escenario pesimista (producción máxima + promoción), deja una holgura de **US$ 57.512** y proyecta **4.345.350** de audiencia base, **6.518.025** de alcance bruto y **2.933.111** de alcance ajustado por riesgo. Incluye 9 géneros, 11 países, 7 idiomas y 5 regiones. La alternativa de comprar un título de catálogo como ancla **no es recomendable**: con un ancla confiable (≥ 50 votos) es **infactible** dentro del presupuesto; con un ancla de pocos votos reduce la audiencia ~30% y la viabilidad de 79,8 a 59,6.
"""
    )
)

celdas.append(
    md(
        r"""
## 0. Cómo leer este notebook

Este notebook no es un conjunto de gráficos sueltos: es la **trazabilidad completa de una decisión**. Cada sección responde una pregunta que un evaluador podría hacer en la defensa.

| Tipo de dato | Qué significa | Ejemplos en este caso |
|---|---|---|
| **Original** | Viene tal cual de la fuente, sin modificarlo. | Catálogo de 32.471 títulos, tablas puente de género/país/idioma, dimensiones de países e idiomas. |
| **Transformado** | Se construyó a partir de datos originales con una regla explícita. | Unión por `contenido_id`, traducción de países/géneros/idiomas, asignación de región, normalización 0-100, portafolio seleccionado. |
| **Estimado** | Es una síntesis estadística de la muestra. | Rating mediano, participación regional, mediana de costo. No son parámetros poblacionales. |
| **Simulado** | Fue generado por el caso o por el modelo; **no es una observación histórica**. | Los 480 cortos ficticios, sus costos/audiencia/cultural/viabilidad, los 400 costos de adaptación y los 5 canales de promoción. |

**Regla de oro:** ningún número simulado se presenta como promesa de ingresos. La recomendación es un ejercicio de decisión bajo incertidumbre, no un *forecast*.
"""
    )
)

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
celdas.append(
    code(
        r"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from IPython.display import Image, display

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import data as dm
from src import portfolio as pf
from src import charts as ch

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

print("Raíz del proyecto:", ROOT)
print("pandas", pd.__version__, "| numpy", np.__version__)
print("Modelo:", "scipy.optimize.milp (HiGHS)")
"""
    )
)

celdas.append(
    code(
        r"""
datos = dm.cargar_datos()
candidatos = pf.cargar_candidatos()
contexto = pf.cargar_contexto()
calidad = dm.tabla_calidad(datos)
canales = pf.cargar_canales()

print(f"Candidatos G03: {len(candidatos):,}")
print(candidatos["tipo_candidato"].value_counts().to_string())
print(f"Catálogo original: {len(contexto['real']):,} títulos")
print(f"Canales simulados: {len(canales)}")
"""
    )
)

# ---------------------------------------------------------------------------
# 1. Problema
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 1. Problema de decisión

Una productora/área de contenidos tiene **US$ 4.000.000** para un ciclo de 15 proyectos de animación y cortometrajes. No puede producir todo lo que existe en el catálogo ni puede financiar los 880 registros del archivo G03: tiene que **elegir un portafolio** y **un canal de promoción**.

La decisión tiene tres partes que no se pueden separar:

1. **Qué producir:** 15 títulos, con al menos 6 y como máximo 10 animados.
2. **Cómo diversificar:** evitar que todo el portafolio dependa de un solo género, país, idioma o región.
3. **Cómo distribuirlo:** elegir un canal con su inversión, multiplicador de audiencia y tasa de éxito.

**Criterios de evaluación:** costo, audiencia, valor cultural, viabilidad, diversidad, formato/técnica/género y sensibilidad a supuestos.

| Restricción | Valor | Justificación |
|---|---:|---|
| Presupuesto total | US$ 4.000.000 | Dato del caso. |
| Títulos | 15 exactos | Dato del caso. |
| Animación | 6 a 10 | Política editorial del equipo: mayoría de animación, sin excluir acción real. |
| Máx. por género principal | 2 | Evita concentración narrativa. |
| Máx. por país | 2 | Evita dependencia de un solo mercado. |
| Máx. por idioma | 4 | Equilibra cobertura y costo de localización. |
| Máx. por región | 4 | Diversidad geográfica. |
| Costeo | `costo_max_SIM` | Escenario pesimista: reserva contingencia. |
| Promoción | US$ 550.000 | Canal “Plataforma propia” (base). |
| Presupuesto de producción | US$ 3.450.000 | 4.000.000 − 550.000. |
"""
    )
)

# ---------------------------------------------------------------------------
# 2. Datos
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 2. Datos y trazabilidad

Los archivos están en `data/`. El catálogo es la tabla maestra; las tablas puente permiten más de un género, país o idioma por título. Las dimensiones traducen códigos a etiquetas y asignan región analítica.

**Decisión de modelado:** la unidad es `contenido_id`. Se valida que sea única en el catálogo y en proyectos. Las tablas puente se usan para contexto y conteos, no para duplicar filas del portafolio.
"""
    )
)

celdas.append(
    code(
        r"""
tabla_archivos = pd.DataFrame(
    [
        {"archivo": nombre, "filas": len(df), "columnas": df.shape[1]}
        for nombre, df in datos.items()
    ]
).sort_values("filas", ascending=False)
display(tabla_archivos.style.hide(axis="index"))
"""
    )
)

celdas.append(
    md(
        r"""
### 2.1 Calidad de datos: hallazgos que cambian la decisión

Antes de modelar se auditó: llaves, duplicados, cobertura de tablas puente, valores faltantes, distribución de costos y años. Estos son los hallazgos que un evaluador debería conocer.
"""
    )
)

celdas.append(code(r"""display(calidad.style.hide(axis="index"))"""))

celdas.append(
    md(
        r"""
### 2.2 Las cinco trampas del caso

1. **880 no son 880 proyectos nuevos.** Son **480 cortos ficticios + 400 títulos que ya existen en el catálogo**. Los 400 tienen un costo de adaptación/reedición hipotético, no un presupuesto histórico.
2. **Los años de los cortos son artificiales.** Hay exactamente 30 cortos por año entre 2010 y 2025. No se puede inferir una tendencia de demanda con eso.
3. **Los costos del catálogo son incomparables.** Un título de catálogo cuesta en mediana ~US$ 7,8 M; un corto nuevo ~US$ 196 k (casi 40 veces más). No es el mismo producto ni el mismo riesgo.
4. **Faltante no es cero.** Presupuesto o recaudación nulos no significan US$ 0. Rellenarlos con cero habría creado falsos ceros y sesgado cualquier rentabilidad.
5. **Las métricas de decisión son SIM.** Audiencia, valor cultural, viabilidad y canales son escenarios inventados. El catálogo original solo aporta contexto, no demanda futura.
"""
    )
)

celdas.append(
    code(
        r"""
pro = datos["proyectos"]
cat = datos["catalogo"]

print("Proyectos G03 por línea:")
display(pro["linea"].value_counts().to_frame("filas"))

print("Origen de los registros del catálogo:")
display(cat["origen_registro"].value_counts().to_frame("filas"))

print("Cortos por año (se repiten 30 por año):")
cortos_cat = cat[cat["formato"] == "Cortometraje"]
display(cortos_cat["anio_estreno"].value_counts().sort_index().to_frame("cortos"))

print("Costo por línea (US$):")
display(
    pro.groupby("linea")["costo_desarrollo_SIM_usd"]
    .agg(["count", "min", "median", "max"])
    .style.format("{:,.0f}")
)
"""
    )
)

celdas.append(
    code(
        r"""
anclas = pro[pro["linea"] == "Animación catálogo"]
print(f"Títulos de catálogo con costo central >= US$ 4,31M: {(anclas['costo_desarrollo_SIM_usd'] >= 4_310_000).sum()} de {len(anclas)}")
print(f"Títulos de catálogo con costo máximo >= US$ 4,31M: {(anclas['costo_max_SIM_usd'] >= 4_310_000).sum()} de {len(anclas)}")
print(f"Presupuesto total del caso: US$ {pf.PRESUPUESTO_TOTAL:,.0f}")
print(f"Producción disponible con plataforma propia: US$ {pf.PRESUPUESTO_TOTAL - 550_000:,.0f}")

print("\nCobertura de tablas puente:")
for nombre, tabla in [("género", datos["genero"]), ("país", datos["pais"]), ("idioma", datos["idioma"])]:
    print(f"- {nombre}: {tabla['contenido_id'].nunique():,} contenidos de {len(cat):,} ({tabla['contenido_id'].nunique()/len(cat)*100:.1f}%)")
"""
    )
)

# ---------------------------------------------------------------------------
# 3. Contexto
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 3. Contexto: ¿por qué animación?

La animación no se elige por intuición. En el catálogo original, los títulos de animación tienen **mejor rating mediano** que los de no animación, tanto entre los títulos con rating informado como en el subconjunto con al menos 50 votos. Además, la animación está **concentrada geográficamente**: Asia-Pacífico y Norteamérica dominan. Esa concentración es una oportunidad para un portafolio diverso, no una razón para copiar la estructura existente.

**Cuidado con la inferencia:** rating alto no equivale a audiencia futura ni a rentabilidad. El rating es una señal de calidad percibida de la fuente, no una función de demanda.
"""
    )
)

celdas.append(
    code(
        r"""
display(
    contexto["comparacion_confiable"]
    .rename(columns={
        "tipo": "Tipo",
        "titulos": "Títulos",
        "rating_mediana": "Rating mediano",
        "rating_promedio": "Rating promedio",
        "votos_mediana": "Votos mediana",
        "pct_bien_evaluados": "% con rating ≥ 7",
    })
    .style.format({
        "Rating mediano": "{:.2f}",
        "Rating promedio": "{:.2f}",
        "Votos mediana": "{:,.1f}",
        "% con rating ≥ 7": "{:.1f}%",
        "Títulos": "{:,.0f}",
    })
    .hide(axis="index")
)

display(Image(filename=ch.grafico_catalogo_rating(contexto)))
"""
    )
)

celdas.append(
    code(
        r"""
display(Image(filename=ch.grafico_catalogo_region(contexto)))
display(Image(filename=ch.grafico_catalogo_pais(contexto)))
display(Image(filename=ch.grafico_animacion_generos(contexto)))

anim_ids = set(contexto["animacion"]["contenido_id"])
gen_anim = datos["genero"][datos["genero"]["contenido_id"].isin(anim_ids)]
kids_ids = set(gen_anim[gen_anim["genero"] == "Kids"]["contenido_id"])
fam_ids = set(gen_anim[gen_anim["genero"] == "Family"]["contenido_id"])
ni_kids_ni_fam = len(anim_ids - (kids_ids | fam_ids))
print(f"Títulos animados originales: {len(anim_ids):,}")
print(f"Con género Infantil (Kids):  {len(kids_ids):,} ({len(kids_ids)/len(anim_ids)*100:.1f}%)")
print(f"Con género Familia (Family): {len(fam_ids):,} ({len(fam_ids)/len(anim_ids)*100:.1f}%)")
print(f"Ni Kids ni Family:           {ni_kids_ni_fam:,} ({ni_kids_ni_fam/len(anim_ids)*100:.1f}%)")
"""
    )
)

celdas.append(
    md(
        r"""
**Lectura:** la animación tiene un rating mediano de **7,3** con ≥ 50 votos, frente a **6,6** de no animación; además, **69,6%** de los títulos animados confiables tiene rating ≥ 7, versus **33,3%** de los no animados. Pero el catálogo animado está concentrado: **Japón 46,0%**, **Estados Unidos 23,1%**, **China 6,6%**; América Latina solo **1,2%**.

**Animación ≠ público infantil (advertencia del brief):** de 4.069 títulos animados originales, **62,1%** no corresponde a *Infantil* (14,9%) ni a *Familia* (28,0%); lideran *Comedia* (46,1%), *Sci-Fi y fantasía* (24,1%), *Acción y aventura* (23,8%) y *Drama* (17,0%). En cuanto a **formato × técnica × género**, elegir *cortometrajes* (≤40 min) cuesta ~40× menos que adaptar catálogo y permite combinar 10 animados + 5 acción real en 9 géneros diversos (solo 2/15 Familia).

Eso justifica producir animación **nueva y diversa**, no comprar adaptaciones caras de un catálogo ya concentrado.
"""
    )
)

celdas.append(
    code(
        r"""
display(Image(filename=ch.grafico_costo_tipo(candidatos)))

cortos = candidatos[candidatos["es_corto"]]
anclas_c = candidatos[candidatos["es_ancla"]]
print(f"Mediana corto nuevo:  US$ {cortos['costo_central'].median():,.0f}")
print(f"Mediana catálogo:     US$ {anclas_c['costo_central'].median():,.0f}")
print(f"Ratio de medianas:    {anclas_c['costo_central'].median() / cortos['costo_central'].median():,.1f}x")
"""
    )
)

# ---------------------------------------------------------------------------
# 4. Metodología
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 4. Metodología: cómo se eligen los 15

### 4.1 Universo de candidatos

La estrategia base usa **solo los 480 cortos nuevos**. Los 400 títulos de catálogo se reservan para una **estrategia alternativa** (ancla), porque no son proyectos nuevos: son adaptaciones/reediciones con costo hipotético y derechos ya existentes. Mezclarlos en la base compararía peras con manzanas.

Los puntajes se normalizan sobre los **880 candidatos** para que sean comparables entre escenarios. La selección base solo puede elegir cortos.

### 4.2 Índice de prioridad

Para cada candidato $i$ y cada criterio $x \in \{\text{audiencia}, \text{cultura}, \text{viabilidad}\}$:

$$
S_{i,x} = 100 \times \frac{x_i - \min(x)}{\max(x) - \min(x)}
$$

$$
\text{Score}_i = 0{,}45\,S_{i,\text{aud}} + 0{,}30\,S_{i,\text{cult}} + 0{,}25\,S_{i,\text{viab}}
$$

**Por qué estos pesos:** el caso prioriza alcance de audiencia, pero exige valor cultural y viabilidad. 45/30/25 es una decisión de política, no una verdad objetiva. En la sección 8 se prueba qué pasa si se cambian.

### 4.3 Modelo de optimización

Sea $y_i \in \{0,1\}$ la decisión de seleccionar el título $i$:

$$
\max \sum_i \text{Score}_i \, y_i
$$

sujeto a:

$$
\sum_i y_i = 15
$$

$$
\sum_i \text{costo\_max}_i \, y_i \le 3.450.000
$$

$$
6 \le \sum_i \text{anim}_i \, y_i \le 10
$$

$$
\sum_{i \in g} y_i \le 2 \quad \forall g \in \text{géneros principales}
$$

$$
\sum_{i \in p} y_i \le 2 \quad \forall p \in \text{países}; \qquad
\sum_{i \in l} y_i \le 4 \quad \forall l \in \text{idiomas}; \qquad
\sum_{i \in r} y_i \le 4 \quad \forall r \in \text{regiones}
$$

**Por qué `costo_max`:** el costo central es el escenario esperado; el máximo es la reserva pesimista. Usar el máximo evita que un sobrecosto normal rompa el presupuesto. Es una decisión conservadora y se declara como supuesto.

**Solver:** `scipy.optimize.milp` (HiGHS), 15 variables binarias efectivas sobre 480 candidatos, restricciones de diversidad, tiempo límite 60 s, *gap* relativo 0.
"""
    )
)

celdas.append(
    code(
        r"""
top = (
    candidatos[candidatos["es_corto"]]
    .nlargest(10, "score_base")
    .loc[:, ["titulo", "tecnica", "genero", "pais", "region", "idioma", "costo_max", "audiencia", "valor_cultural", "viabilidad", "score_base"]]
    .rename(columns={
        "titulo": "Título", "tecnica": "Técnica", "genero": "Género", "pais": "País",
        "region": "Región", "idioma": "Idioma", "costo_max": "Costo máx.",
        "audiencia": "Audiencia", "valor_cultural": "Cultural", "viabilidad": "Viabilidad",
        "score_base": "Score",
    })
)
display(
    top.style.format({
        "Costo máx.": "US${:,.0f}", "Audiencia": "{:,.0f}", "Cultural": "{:.0f}",
        "Viabilidad": "{:.0f}", "Score": "{:.1f}",
    }).hide(axis="index")
)
print("Estos son los mejores por score individual, pero NO necesariamente los 15 del portafolio: las cuotas y el presupuesto obligan a sustituir varios.")
"""
    )
)

# ---------------------------------------------------------------------------
# 5. Portafolio base
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 5. Portafolio recomendado

Se ejecuta el modelo completo con el canal base **Plataforma propia** (promoción US$ 550.000, multiplicador 1,5, tasa de éxito 45%).
"""
    )
)

celdas.append(
    code(
        r"""
res = pf.calcular_resultados(candidatos=candidatos, canales=canales)
sel = res["seleccion_base"]
ev = res["evaluacion_base"]

print(f"¿Factible? {res['base_resultado']['factible']}  |  {res['base_resultado']['estado']}")
print(f"Títulos: {len(sel)}  |  Animados: {ev['n_animacion']}  |  Acción real: {ev['n_accion_real']}")
"""
    )
)

celdas.append(
    code(
        r"""
tabla = res["tabla_base"].copy()
tabla = tabla.rename(columns={
    "contenido_id": "ID", "titulo": "Título", "tipo_candidato": "Tipo",
    "tecnica": "Técnica", "genero": "Género", "pais": "País", "region": "Región",
    "idioma": "Idioma", "minutos": "Min.", "costo_central": "Costo central",
    "costo_min": "Costo mín.", "costo_max": "Costo máx.", "audiencia": "Audiencia",
    "valor_cultural": "Cultural", "viabilidad": "Viabilidad", "score_base": "Score",
    "participacion_audiencia_pct": "% audiencia",
})
cols = ["Título", "Técnica", "Género", "País", "Región", "Idioma", "Min.", "Costo central", "Costo máx.", "Audiencia", "Cultural", "Viabilidad", "Score", "% audiencia"]
display(
    tabla[cols].style.format({
        "Min.": "{:.0f}", "Costo central": "US${:,.0f}", "Costo máx.": "US${:,.0f}",
        "Audiencia": "{:,.0f}", "Cultural": "{:.0f}", "Viabilidad": "{:.0f}",
        "Score": "{:.1f}", "% audiencia": "{:.1f}%",
    }).hide(axis="index")
)
"""
    )
)

celdas.append(
    code(
        r"""
metricas = pd.DataFrame([
    ("Títulos", f"{ev['n_titulos']}"),
    ("Animación / acción real", f"{ev['n_animacion']} / {ev['n_accion_real']}"),
    ("Costo producción central", f"US$ {ev['costo_produccion_central']:,.0f}"),
    ("Costo producción mínimo", f"US$ {ev['costo_produccion_min']:,.0f}"),
    ("Costo producción máximo", f"US$ {ev['costo_produccion_max']:,.0f}"),
    ("Promoción", f"US$ {ev['promocion']:,.0f}"),
    ("Costo total máximo", f"US$ {ev['costo_total_max']:,.0f}"),
    ("Holgura vs. US$ 4M", f"US$ {pf.PRESUPUESTO_TOTAL - ev['costo_total_max']:,.0f}"),
    ("Audiencia base", f"{ev['audiencia_base']:,.0f}"),
    ("Alcance bruto (x1,5)", f"{ev['alcance_bruto']:,.0f}"),
    ("Alcance ajustado por riesgo (45%)", f"{ev['alcance_ajustado_riesgo']:,.0f}"),
    ("Costo por mil de alcance ajustado", f"US$ {ev['costo_por_mil_alcance_riesgo']:,.0f}"),
    ("Valor cultural promedio", f"{ev['valor_cultural_promedio']:.1f} / 100"),
    ("Viabilidad promedio", f"{ev['viabilidad_promedio']:.1f} / 100"),
    ("Géneros / países / idiomas / regiones", f"{ev['n_generos']} / {ev['n_paises']} / {ev['n_idiomas']} / {ev['n_regiones']}"),
    ("Regiones: LATAM / Asia / Europa / África / Norteamérica", f"{ev['n_latam']} / {ev['n_asia']} / {ev['n_europa']} / {ev['n_africa']} / {ev['n_norteamerica']}"),
    ("Duración total", f"{ev['minutos_totales']:.0f} minutos"),
], columns=["Indicador", "Valor"])
display(metricas.style.hide(axis="index"))
"""
    )
)

celdas.append(code(r"""display(Image(filename=ch.grafico_presupuesto(ev)))"""))
celdas.append(code(r"""display(Image(filename=ch.grafico_portafolio_audiencia(sel)))"""))
celdas.append(code(r"""display(Image(filename=ch.grafico_diversidad(sel)))"""))

celdas.append(
    md(
        r"""
**Lectura del portafolio base.**

- **Costo:** el escenario central es US$ 2.423.210; el máximo es US$ 3.392.488. Con promoción, el total máximo es **US$ 3.942.488**. La holgura es **US$ 57.512**, equivalente a **1,5%** del presupuesto. Es un colchón delgado, pero existe porque se costeó con el máximo, no con el central.
- **Audiencia:** 4.345.350 personas base; con el multiplicador 1,5 de plataforma propia, 6.518.025 de alcance bruto; con 45% de éxito, **2.933.111** ajustado por riesgo. Es el mayor alcance ajustado entre los cinco canales.
- **Calidad:** valor cultural promedio **85,0** y viabilidad **79,8**. El portafolio no es el top 15 de audiencia: cambia títulos para cumplir cuotas y sostener viabilidad.
- **Diversidad:** 9 géneros, 11 países, 7 idiomas y 5 regiones. **4 títulos de América Latina**, 4 de Asia-Pacífico, 4 de Europa, 1 de Medio Oriente/África y 2 de Norteamérica.
- **Técnica:** 10 animados y 5 de acción real, dentro del rango 6–10. La animación es mayoría, pero no monopolio.
"""
    )
)

# ---------------------------------------------------------------------------
# 6. Canal
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 6. Canal de distribución: ¿plataforma propia o distribución internacional?

El alcance bruto premia a la distribución internacional (multiplicador 1,7), pero su tasa de éxito es solo **21%**. El alcance ajustado por riesgo multiplica el alcance bruto por la probabilidad de éxito. Esa es la métrica que usa la decisión, porque no todo el alcance se convierte en valor esperado.

Se comparan dos formas:

1. **Portafolio fijo:** los mismos 15 títulos bajo cada canal. Aísla el efecto del canal.
2. **Reoptimización:** cada canal tiene su propio presupuesto de producción (4M − promoción) y elige su portafolio. Refleja la decisión conjunta.
"""
    )
)

celdas.append(
    code(
        r"""
canales_fijos = res["canales_fijos"].copy()
display(
    canales_fijos[["canal", "promocion", "tasa_exito", "multiplicador", "alcance_bruto", "alcance_ajustado_riesgo", "costo_total_max"]]
    .rename(columns={
        "canal": "Canal", "promocion": "Promoción", "tasa_exito": "Tasa de éxito",
        "multiplicador": "Multiplicador", "alcance_bruto": "Alcance bruto",
        "alcance_ajustado_riesgo": "Alcance ajustado", "costo_total_max": "Costo total máximo",
    })
    .style.format({
        "Promoción": "US${:,.0f}", "Tasa de éxito": "{:.0%}", "Multiplicador": "{:.1f}x",
        "Alcance bruto": "{:,.0f}", "Alcance ajustado": "{:,.0f}", "Costo total máximo": "US${:,.0f}",
    }).hide(axis="index")
)
display(Image(filename=ch.grafico_canal(canales_fijos)))
"""
    )
)

celdas.append(
    code(
        r"""
reopt = res["canales_reoptimizados"].copy()
display(
    reopt[["canal", "n_animacion", "n_generos", "n_paises", "n_idiomas", "n_regiones", "costo_produccion_max", "costo_total_max", "audiencia_base", "alcance_ajustado_riesgo", "valor_cultural_promedio", "viabilidad_promedio"]]
    .rename(columns={
        "canal": "Canal", "n_animacion": "Animados", "n_generos": "Géneros",
        "n_paises": "Países", "n_idiomas": "Idiomas", "n_regiones": "Regiones",
        "costo_produccion_max": "Costo prod. máx.", "costo_total_max": "Costo total máx.",
        "audiencia_base": "Audiencia", "alcance_ajustado_riesgo": "Alcance ajustado",
        "valor_cultural_promedio": "Cultural", "viabilidad_promedio": "Viabilidad",
    })
    .style.format({
        "Costo prod. máx.": "US${:,.0f}", "Costo total máx.": "US${:,.0f}",
        "Audiencia": "{:,.0f}", "Alcance ajustado": "{:,.0f}",
        "Cultural": "{:.1f}", "Viabilidad": "{:.1f}",
    }).hide(axis="index")
)
print("La reoptimización confirma el orden: plataforma propia sigue liderando el alcance ajustado por riesgo.")
"""
    )
)

celdas.append(
    md(
        r"""
**Resultado:** con el mismo portafolio, plataforma propia genera **2,93 M** de alcance ajustado; distribución internacional genera **1,55 M** pese a tener mayor alcance bruto (**7,39 M** vs **6,52 M**). La razón es la tasa de éxito: 45% vs 21%. Festivales queda en **1,72 M**, programación educativa en **1,41 M** y contenido de marca en **1,26 M**.

**Punto de quiebre:** si la tasa de éxito de plataforma propia cayera por debajo de **23,8%**, distribución internacional la superaría en alcance ajustado, manteniendo todo lo demás constante. Es el supuesto que más puede cambiar la recomendación.
"""
    )
)

celdas.append(
    code(
        r"""
sens_tasa = res["sensibilidad_tasa_exito"]
print(f"Tasa base plataforma propia: {sens_tasa['tasa_base_objetivo']:.0%}")
print(f"Punto de quiebre frente a distribución internacional: {sens_tasa['punto_quiebre']:.1%}")
display(Image(filename=ch.grafico_break_even(sens_tasa)))
"""
    )
)

# ---------------------------------------------------------------------------
# 7. Ancla
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 7. Estrategia alternativa: comprar un título de catálogo como ancla

La alternativa editorial es usar **1 título de catálogo** como ancla de marca y completar con **14 cortos nuevos**. Tiene sentido narrativo: un título conocido puede atraer audiencia. Pero el caso tiene dos problemas: costo y evidencia.

Se prueban dos variantes:

- **Ancla confiable:** exige al menos 50 votos en la fuente. Es una regla mínima de evidencia, no una garantía.
- **Cualquier ancla:** permite títulos con pocos votos. Es la versión “barata”, pero con alta incertidumbre.
"""
    )
)

celdas.append(
    code(
        r"""
comp = res["comparacion_estrategias"].copy()
display(
    comp[["estrategia", "factible", "n_titulos", "audiencia_base", "alcance_ajustado_riesgo", "valor_cultural_promedio", "viabilidad_promedio", "costo_total_max"]]
    .rename(columns={
        "estrategia": "Estrategia", "factible": "Factible", "n_titulos": "Títulos",
        "audiencia_base": "Audiencia", "alcance_ajustado_riesgo": "Alcance ajustado",
        "valor_cultural_promedio": "Cultural", "viabilidad_promedio": "Viabilidad",
        "costo_total_max": "Costo total máx.",
    })
    .style.format({
        "Títulos": "{:.0f}", "Audiencia": "{:,.0f}", "Alcance ajustado": "{:,.0f}",
        "Cultural": "{:.1f}", "Viabilidad": "{:.1f}", "Costo total máx.": "US${:,.0f}",
    }).hide(axis="index")
)

ancla_sel = res["anclas"]["ancla_cualquiera"]["seleccion"]
display(
    ancla_sel[ancla_sel["es_ancla"]][["titulo", "pais", "idioma", "costo_max", "audiencia", "valor_cultural", "viabilidad", "votos_numero_fuente"]]
    .rename(columns={
        "titulo": "Ancla", "pais": "País", "idioma": "Idioma", "costo_max": "Costo máx.",
        "audiencia": "Audiencia", "valor_cultural": "Cultural", "viabilidad": "Viabilidad",
        "votos_numero_fuente": "Votos",
    })
    .style.format({
        "Costo máx.": "US${:,.0f}", "Audiencia": "{:,.0f}", "Cultural": "{:.0f}",
        "Viabilidad": "{:.0f}", "Votos": "{:,.0f}",
    }).hide(axis="index")
)
"""
    )
)

celdas.append(
    code(
        r"""
anclas_conf = candidatos[(candidatos["es_ancla"]) & (candidatos["votos_numero_fuente"] >= 50)].sort_values("costo_max")
ancla_mas_barata = anclas_conf.iloc[0]
catorce_mas_baratos = candidatos[candidatos["es_corto"]].nsmallest(14, "costo_max")

print("Prueba de infactibilidad del ancla confiable:")
print(f"- Ancla confiable más barata: {ancla_mas_barata['titulo']} (costo máx. US$ {ancla_mas_barata['costo_max']:,.0f}; {ancla_mas_barata['votos_numero_fuente']:.0f} votos)")
print(f"- 14 cortos más baratos (cota inferior): US$ {catorce_mas_baratos['costo_max'].sum():,.0f}")
print(f"- Suma mínima: US$ {ancla_mas_barata['costo_max'] + catorce_mas_baratos['costo_max'].sum():,.0f}")
print(f"- Presupuesto de producción: US$ {res['presupuesto_produccion']:,.0f}")
print(f"- Déficit mínimo: US$ {ancla_mas_barata['costo_max'] + catorce_mas_baratos['costo_max'].sum() - res['presupuesto_produccion']:,.0f}")
"""
    )
)

celdas.append(
    code(
        r"""
# ¿Cuántas anclas permiten completar 14 cortos con cuotas?
cortos_pool = candidatos[candidatos["es_corto"]]
filas = []
for _, ancla in candidatos[(candidatos["es_ancla"]) & (candidatos["costo_max"] <= res["presupuesto_produccion"])].iterrows():
    pool = pd.concat([cortos_pool, ancla.to_frame().T], ignore_index=True)
    prueba = pf.seleccionar(
        pool,
        presupuesto_produccion=res["presupuesto_produccion"],
        min_ancla=1,
        max_ancla=1,
    )
    if prueba["factible"]:
        filas.append({
            "Ancla": ancla["titulo"],
            "Votos": ancla["votos_numero_fuente"],
            "Costo máximo": ancla["costo_max"],
            "Viabilidad": ancla["viabilidad"],
            "Audiencia del portafolio": prueba["seleccion"]["audiencia"].sum(),
        })

tabla_anclas = pd.DataFrame(filas).sort_values("Votos", ascending=False)
display(
    tabla_anclas.style.format({
        "Votos": "{:,.0f}", "Costo máximo": "US${:,.0f}", "Viabilidad": "{:.0f}",
        "Audiencia del portafolio": "{:,.0f}",
    }).hide(axis="index")
)
print(f"Anclas que caben individualmente: {((candidatos['es_ancla']) & (candidatos['costo_max'] <= res['presupuesto_produccion'])).sum()}")
print(f"Anclas que permiten completar el portafolio: {len(tabla_anclas)}")
print(f"Anclas factibles con >=50 votos: {(tabla_anclas['Votos'] >= 50).sum()}")
"""
    )
)

celdas.append(
    md(
        r"""
**Lectura:** la estrategia con ancla confiable es **infactible** por una razón simple y defendible: el ancla confiable más barata (`Missing Link`, 860 votos, costo máximo US$ 2.952.070) más los 14 cortos más baratos (US$ 605.717) suman **US$ 3.557.787**, por encima del presupuesto de producción de **US$ 3.450.000**. No hace falta ni siquiera aplicar las cuotas de diversidad: el presupuesto solo ya la descarta.

El **óptimo con ancla** es `The Island of Siliang`, con **11 votos** y viabilidad **32**. De las 10 anclas que caben individualmente en el presupuesto, solo **3** permiten completar los 14 cortos con las cuotas de diversidad, y las tres tienen menos de 50 votos. El portafolio resultante baja la audiencia de 4,35 M a **3,05 M** (−30%) y la viabilidad promedio de 79,8 a **59,6**. No es una alternativa que se pueda defender con la evidencia disponible.

**Si el precio del ancla cambiara:** para que `Missing Link` cupiera con 14 cortos, su costo máximo tendría que bajar a ~US$ 2,84 M (≈3,7% menos). Ese es el umbral de negociación. Aun así, habría que comparar su aporte de audiencia y viabilidad contra los 15 cortos.
"""
    )
)

celdas.append(code(r"""display(Image(filename=ch.grafico_ancla(comp)))"""))

# ---------------------------------------------------------------------------
# 8. Sensibilidades
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 8. Sensibilidades: ¿qué tan frágil es la recomendación?

Una recomendación sin sensibilidad es una opinión. Se prueban cuatro dimensiones: presupuesto, pesos, cuotas de diversidad y sobrecosto. Además, ya se probó la tasa de éxito del canal.
"""
    )
)

celdas.append(
    code(
        r"""
sens_pres = res["sensibilidad_presupuesto"].copy()
display(
    sens_pres[["presupuesto_total", "presupuesto_produccion", "factible", "costo_produccion_max", "costo_total_max", "audiencia_base", "alcance_ajustado_riesgo", "valor_cultural_promedio", "viabilidad_promedio", "n_paises", "n_idiomas"]]
    .rename(columns={
        "presupuesto_total": "Presupuesto total", "presupuesto_produccion": "Producción",
        "factible": "Factible", "costo_produccion_max": "Costo prod. máx.",
        "costo_total_max": "Costo total máx.", "audiencia_base": "Audiencia",
        "alcance_ajustado_riesgo": "Alcance ajustado", "valor_cultural_promedio": "Cultural",
        "viabilidad_promedio": "Viabilidad", "n_paises": "Países", "n_idiomas": "Idiomas",
    })
    .style.format({
        "Presupuesto total": "US${:,.0f}", "Producción": "US${:,.0f}",
        "Costo prod. máx.": "US${:,.0f}", "Costo total máx.": "US${:,.0f}",
        "Audiencia": "{:,.0f}", "Alcance ajustado": "{:,.0f}",
        "Cultural": "{:.1f}", "Viabilidad": "{:.1f}",
    }).hide(axis="index")
)
display(Image(filename=ch.grafico_sensibilidad_presupuesto(sens_pres)))
"""
    )
)

celdas.append(
    md(
        r"""
**Presupuesto:** con US$ 3,0 M totales el portafolio sigue siendo factible y la audiencia apenas baja a 4,28 M; con US$ 4,5 M o US$ 5,0 M el portafolio se satura (costo máximo seleccionado ~US$ 3,75 M) y la audiencia ya no sube. **Más presupuesto no compra más alcance** porque los límites son los 15 títulos y las cuotas, no el dinero. El presupuesto de US$ 4 M del caso es suficiente; el problema es de asignación, no de tamaño.
"""
    )
)

celdas.append(
    code(
        r"""
sens_pesos = res["sensibilidad_pesos"].copy()
display(
    sens_pesos[["escenario", "peso_audiencia", "peso_cultura", "peso_viabilidad", "n_animacion", "costo_total_max", "audiencia_base", "alcance_ajustado_riesgo", "valor_cultural_promedio", "viabilidad_promedio", "coincidencia_con_base"]]
    .rename(columns={
        "escenario": "Escenario", "peso_audiencia": "Peso aud.", "peso_cultura": "Peso cult.",
        "peso_viabilidad": "Peso viab.", "n_animacion": "Animados",
        "costo_total_max": "Costo total máx.", "audiencia_base": "Audiencia",
        "alcance_ajustado_riesgo": "Alcance ajustado", "valor_cultural_promedio": "Cultural",
        "viabilidad_promedio": "Viabilidad", "coincidencia_con_base": "Coincidencia con base",
    })
    .style.format({
        "Peso aud.": "{:.0%}", "Peso cult.": "{:.0%}", "Peso viab.": "{:.0%}",
        "Costo total máx.": "US${:,.0f}", "Audiencia": "{:,.0f}",
        "Alcance ajustado": "{:,.0f}", "Cultural": "{:.1f}", "Viabilidad": "{:.1f}",
        "Coincidencia con base": "{:.1f}%",
    }).hide(axis="index")
)
display(Image(filename=ch.grafico_sensibilidad_pesos(sens_pesos)))
"""
    )
)

celdas.append(
    md(
        r"""
**Pesos:** al mover los pesos, la coincidencia con el portafolio base va de **53% a 100%**. El escenario con más audiencia sube el alcance a 3,09 M, pero baja viabilidad a 74,3 y cultura a 82,4. El escenario con más viabilidad sube viabilidad a 89,9, pero baja audiencia a 3,89 M. **La estrategia de 15 cortos se mantiene; cambian los títulos y el balance.** Eso es robustez estructural, no rigidez numérica.
"""
    )
)

celdas.append(
    code(
        r"""
con = res["sensibilidad_cuotas"]["con_cuotas"]["evaluacion"]
sin = res["sensibilidad_cuotas"]["sin_cuotas"]["evaluacion"]
comparacion_cuotas = pd.DataFrame([
    ("Audiencia base", f"{con['audiencia_base']:,.0f}", f"{sin['audiencia_base']:,.0f}", f"{(sin['audiencia_base']/con['audiencia_base']-1)*100:+.1f}%"),
    ("Géneros", con["n_generos"], sin["n_generos"], f"{sin['n_generos']-con['n_generos']:+d}"),
    ("Países", con["n_paises"], sin["n_paises"], f"{sin['n_paises']-con['n_paises']:+d}"),
    ("Idiomas", con["n_idiomas"], sin["n_idiomas"], f"{sin['n_idiomas']-con['n_idiomas']:+d}"),
    ("Regiones", con["n_regiones"], sin["n_regiones"], f"{sin['n_regiones']-con['n_regiones']:+d}"),
    ("Títulos LATAM", con["n_latam"], sin["n_latam"], f"{sin['n_latam']-con['n_latam']:+d}"),
    ("Valor cultural", f"{con['valor_cultural_promedio']:.1f}", f"{sin['valor_cultural_promedio']:.1f}", f"{sin['valor_cultural_promedio']-con['valor_cultural_promedio']:+.1f}"),
    ("Viabilidad", f"{con['viabilidad_promedio']:.1f}", f"{sin['viabilidad_promedio']:.1f}", f"{sin['viabilidad_promedio']-con['viabilidad_promedio']:+.1f}"),
], columns=["Indicador", "Con cuotas", "Sin cuotas", "Diferencia"])
display(comparacion_cuotas.style.hide(axis="index"))
print("Costo de las cuotas: la audiencia sube solo 0,8%, pero se pierden 2 géneros y 2 idiomas, y LATAM pasa de 4 a 6 títulos.")
"""
    )
)

celdas.append(
    md(
        r"""
**Cuotas de diversidad:** eliminarlas aumenta la audiencia solo **0,8%** (4,345 M → 4,381 M), pero reduce géneros de 9 a 7 e idiomas de 7 a 5, y concentra 6 de 15 títulos en América Latina. El “costo” de la diversidad es mínimo; el beneficio en cobertura es alto. Es una defensa fuerte de las cuotas.
"""
    )
)

celdas.append(
    code(
        r"""
sens_costo = res["sensibilidad_sobrecosto"].copy()
display(
    sens_costo[["sobrecosto_pct", "costo_total_ajustado", "holgura", "dentro_presupuesto"]]
    .rename(columns={
        "sobrecosto_pct": "Sobrecosto", "costo_total_ajustado": "Costo total ajustado",
        "holgura": "Holgura", "dentro_presupuesto": "Dentro del presupuesto",
    })
    .style.format({
        "Sobrecosto": "{:.1f}%", "Costo total ajustado": "US${:,.0f}", "Holgura": "US${:,.0f}",
    }).hide(axis="index")
)
display(Image(filename=ch.grafico_sobrecosto(sens_costo)))
"""
    )
)

celdas.append(
    md(
        r"""
**Sobrecosto:** la holgura es **US$ 57.512**. Un sobrecosto de **2%** sobre el costo máximo ya rompe el presupuesto (US$ 4.010.338). Pero el costo máximo ya incorpora una reserva de **US$ 969.278** sobre el central; el riesgo real es que el máximo no sea un techo. **Recomendación de gestión:** monitorear el costo por título y activar una revisión si algún proyecto supera su `costo_max` en más de 1,5%.
"""
    )
)

celdas.append(
    md(
        r"""
### 8.1 ¿Qué supuesto cambia la recomendación?

| Supuesto | Valor base | Punto de cambio | Efecto |
|---|---:|---:|---|
| Tasa de éxito de plataforma propia | 45% | **< 23,8%** | Distribución internacional pasa a liderar el alcance ajustado. |
| Sobrecosto sobre el costo máximo | 0% | **> 1,5%** | Se agota la holgura y hay que recortar alcance o reasignar. |
| Presupuesto total | US$ 4,0 M | **> US$ 4,5 M** | El portafolio se satura; más dinero no mejora el alcance. |
| Peso de audiencia | 45% | **60%** | Cambian 5 de 15 títulos; la estrategia de 15 cortos se mantiene. |
| Ancla confiable | ≥ 50 votos | **Costo < ~US$ 2,84 M** | Recién ahí se vuelve factible; habría que comparar su aporte. |

**El supuesto más crítico es la tasa de éxito del canal.** La recomendación de plataforma propia no depende de que el multiplicador sea exactamente 1,5, sino de que la probabilidad de éxito no se desplome por debajo de ~24%.
"""
    )
)

# ---------------------------------------------------------------------------
# 9. Límites
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 9. Limitaciones, ética y supuestos

| Limitación | Por qué importa | Cómo se mitiga |
|---|---|---|
| Métricas SIM | Audiencia, cultura, viabilidad y canales no son observaciones históricas. | Se declara en cada tabla y gráfico; no se presentan como *forecast* de ingresos. |
| No es catálogo de Netflix | El nombre del archivo fuente no acredita disponibilidad en plataforma. | Se trata como muestra audiovisual curada (1.000 títulos por año y tipo). |
| Popularidad ≠ visualizaciones | El índice de popularidad de la fuente no son espectadores reales. | No se utiliza como predictor de demanda ni ingresos. |
| Idioma original ≠ doblaje | El código de idioma original no implica disponibilidad de doblaje o subtítulos. | Se declara explícitamente al analizar diversidad idiomática. |
| Catálogo no probabilístico | Es una muestra de ~1.000 títulos por año/tipo, no la producción mundial. | Se usa para contexto, no para estimar participación de mercado absoluta. |
| Costos de adaptación hipotéticos | Los 400 títulos de catálogo no tienen precio de licencia real. | Se separan como escenario alternativo; no se mezclan con cortos nuevos. |
| País de producción ≠ derechos | Tener producción en un país no implica poder distribuir allí. | Se declara; la región es analítica, no legal. |
| Género principal | Un título puede tener varios géneros; la cuota usa el primero. | Se declara; la tabla puente se usa para contexto. |
| Sin estacionalidad ni competencia | No se modela canibalización, calendario ni competencia de plataformas. | Se recomienda revisar el calendario antes de ejecutar. |
| Costo máximo no es techo físico | Un sobrecosto de 2% rompe el presupuesto. | Reserva de 1,5% + monitoreo por título + cláusula de revisión. |
| Pesos 45/30/25 | Son una decisión de política, no una verdad objetiva. | Sensibilidad de pesos y coincidencia con la base. |
| Ancla con pocos votos | `The Island of Siliang` tiene 11 votos; no es evidencia suficiente. | Se exige ≥ 50 votos para la variante confiable; se reporta la infactibilidad. |
| Horizonte 12 meses | No captura cola larga, ventas internacionales ni licencias posteriores. | Se declara; el caso pide evaluación a 12 meses. |

**Ética:** no se inventan datos para “hacer que el resultado funcione”. Cuando falta un dato, se dice “sin dato”; cuando un escenario es simulado, se etiqueta. La recomendación es condicional y transparente.
"""
    )
)

# ---------------------------------------------------------------------------
# 10. Recomendación
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 10. Recomendación final

1. **Producir 15 cortos nuevos**, no comprar un ancla de catálogo en la base. La mezcla recomendada es **10 animados y 5 de acción real**.
2. **Asignar US$ 3.392.488** de producción en el escenario máximo y **US$ 550.000** a promoción en **plataforma propia**. Total máximo: **US$ 3.942.488**, con holgura de **US$ 57.512**.
3. **Esperar 4.345.350** de audiencia base; **6.518.025** de alcance bruto; **2.933.111** de alcance ajustado por riesgo. No presentar el alcance bruto como si fuera audiencia efectiva.
4. **Mantener las cuotas de diversidad.** Cuestan solo 0,8% de audiencia y evitan un portafolio concentrado: 9 géneros, 11 países, 7 idiomas, 5 regiones, 4 títulos LATAM.
5. **Revisar el supuesto de éxito del canal.** Si la tasa de plataforma propia cae bajo **23,8%**, cambiar a distribución internacional. Si el sobrecosto supera **1,5%**, recortar alcance o reasignar antes de romper el presupuesto.
6. **No adaptar el catálogo** salvo que un ancla confiable baje su costo máximo a ~US$ 2,84 M y demuestre aportar audiencia/viabilidad suficiente. La versión barata con 11 votos no es defendible.

**Frase de cierre para la defensa:** *“No elegimos los 15 títulos más vistos; elegimos el portafolio que maximiza el valor esperado sujeto a presupuesto, técnica y diversidad, y probamos que la recomendación resiste cambios razonables de supuestos.”*
"""
    )
)

# ---------------------------------------------------------------------------
# 11. Reproducibilidad
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## 11. Reproducibilidad

### Estructura del proyecto

```
ADY-ET/
├── data/                  # datos originales + processed/
├── notebooks/             # este notebook
├── src/
│   ├── data.py            # carga, integración, calidad
│   ├── portfolio.py       # MILP, escenarios, sensibilidades
│   └── charts.py          # gráficos estáticos
├── dashboard/app.py       # Streamlit
├── images/                # PNG del informe
├── reports/               # PDF y PPTX
├── docs/                  # briefs y guía
└── README.md
```

### Comandos

```bash
python -m src.data          # procesa candidatos y contexto
python -m src.portfolio     # corre el modelo y exporta resultados
python -m src.charts        # genera los PNG
streamlit run dashboard/app.py
```

### Reglas de reproducibilidad

- Una sola fuente de verdad: `src/portfolio.py` para la decisión.
- Semilla no aplica: el MILP es determinista.
- Fechas y versiones se declaran al inicio.
- Los resultados se exportan a `data/processed/` y el resumen a `resumen_ejecutivo.json`.
"""
    )
)

celdas.append(
    code(
        r"""
rutas = pf.exportar_resultados(res)
rutas_graficos = ch.generar_todos(res, contexto)

print("Tablas exportadas:")
for nombre, ruta in rutas.items():
    print(f"- {nombre}: {ruta.relative_to(ROOT)}")

print("\nGráficos exportados:")
for nombre, ruta in rutas_graficos.items():
    print(f"- {nombre}: {ruta.relative_to(ROOT)}")
"""
    )
)

celdas.append(
    code(
        r"""
# Reproducción directa desde los CSV originales (verificación para defensa individual)
cat_raw = pd.read_csv(ROOT / "data" / "catalogo_audiovisual_2_0.csv", encoding="utf-8-sig")
pro_raw = pd.read_csv(ROOT / "data" / "proyectos_animacion_cortos.csv", encoding="utf-8-sig")
can_raw = pd.read_csv(ROOT / "data" / "canales_distribucion_escenario.csv", encoding="utf-8-sig")

orig_conf = cat_raw[
    (cat_raw["origen_registro"] == "archivo_original_no_verificado")
    & (cat_raw["votos_numero_fuente"] >= 50)
    & (cat_raw["voto_promedio_fuente"] > 0)
]
print("Rating mediano (>=50 votos) directo desde catalogo_audiovisual_2_0.csv:")
print(orig_conf.groupby("es_animacion_fuente")["voto_promedio_fuente"].agg(["count", "median"]))

ids_sel = set(res["seleccion_base"]["contenido_id"])
sel_raw = pro_raw[pro_raw["contenido_id"].isin(ids_sel)]
canal_raw = can_raw.set_index("canal_simulado").loc["Plataforma propia"]
costo_total_check = sel_raw["costo_max_SIM_usd"].sum() + canal_raw["inversion_promocion_usd_SIM"]
alcance_adj_check = (
    sel_raw["audiencia_proyectada_12m_SIM"].sum()
    * canal_raw["multiplicador_audiencia_SIM"]
    * canal_raw["tasa_exito_base_SIM"]
)
print(f"\nVerificación directa portafolio desde CSV originales:")
print(f"- Costo total máximo:          US$ {costo_total_check:,.0f}")
print(f"- Alcance ajustado por riesgo: {alcance_adj_check:,.2f}")
"""
    )
)

celdas.append(
    code(
        r"""
resumen = json.loads((ROOT / "data" / "processed" / "resumen_ejecutivo.json").read_text(encoding="utf-8"))
resumen
"""
    )
)

# ---------------------------------------------------------------------------
# Anexo Q&A
# ---------------------------------------------------------------------------
celdas.append(
    md(
        r"""
## Anexo A. Preguntas probables de defensa

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no usar los 880 candidatos? | Porque 400 no son proyectos nuevos: son títulos del catálogo con costo de adaptación hipotético. Mezclarlos compara peras con manzanas. La estrategia con ancla se evalúa aparte. |
| ¿Por qué costear con el máximo y no con el central? | Porque el presupuesto es un límite duro y el costo es incierto. El máximo es la reserva pesimista; el central se reporta como escenario esperado. |
| ¿Por qué 15 títulos y no más? | Es una restricción del caso. El modelo muestra que con 15 el presupuesto se satura: más dinero no compra más alcance. |
| ¿Por qué 45/30/25? | Es una prioridad de política: audiencia primero, pero sin sacrificar cultura y viabilidad. Se prueba sensibilidad y la estrategia se mantiene. |
| ¿Por qué plataforma propia si internacional tiene más alcance bruto? | Porque el alcance bruto no incorpora la probabilidad de éxito. Ajustado por riesgo, propia rinde 2,93 M vs 1,55 M. |
| ¿Qué pasa si la tasa de éxito propia es menor? | Si cae bajo 23,8%, internacional la supera. Es el supuesto más crítico. |
| ¿Por qué no comprar un ancla conocida? | La más barata con evidencia suficiente cuesta US$ 2,95 M máximo; con 14 cortos supera el presupuesto por US$ 107.787. La única factible tiene 11 votos y baja la viabilidad a 59,6. |
| ¿Las cuotas de diversidad no sacrifican audiencia? | Solo 0,8% (4,345 M → 4,381 M), pero evitan concentrar 6/15 en LATAM y pierden 2 géneros y 2 idiomas. El trade-off es claramente favorable. |
| ¿El rating alto de animación garantiza demanda? | No. Es calidad percibida de la fuente, no demanda futura. Por eso las métricas de decisión son SIM y se declaran como tales. |
| ¿Por qué no usar presupuesto/recaudación del catálogo? | Porque tienen muchos nulos y no son comparables con cortos nuevos. Rellenar con cero crearía falsos ceros. |
| ¿El modelo es reproducible? | Sí: `src/data.py`, `src/portfolio.py` y `src/charts.py`; el MILP es determinista y los resultados se exportan a `data/processed/`. |
| ¿Cuál es la principal limitación? | Que audiencia, cultura, viabilidad y canales son simulados. La recomendación es un ejercicio de decisión, no un pronóstico de ingresos. |
"""
    )
)

# ---------------------------------------------------------------------------
# Construcción
# ---------------------------------------------------------------------------
nb = nbf.v4.new_notebook()
nb["cells"] = celdas
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}

salida = NOTEBOOKS / "01_analisis_G03.ipynb"
nbf.write(nb, salida)
print(f"Notebook creado: {salida}")
print(f"Celdas: {len(celdas)}")
