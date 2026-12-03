"""
Dashboard interactivo del caso G03 — Animación y cortometrajes.

Ejecutar desde la raíz del proyecto:
    streamlit run dashboard/app.py

El dashboard no reimplementa el modelo: usa src/portfolio.py y src/data.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import data as dm
from src import portfolio as pf

# ---------------------------------------------------------------------------
# Configuración visual
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="G03 · Animación y cortometrajes",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

AZUL = "#1f3b57"
AZUL_CLARO = "#6c8ea4"
TEAL = "#2a9d8f"
NARANJA = "#e76f51"
ORO = "#e9c46a"
GRIS = "#8d99ae"
ROJO = "#c1121f"

COLOR_TECNICA = {"Animación": TEAL, "Acción real": ORO}
COLOR_CANAL = [AZUL, TEAL, NARANJA, ORO, GRIS]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    h1, h2, h3 {color: #1f3b57;}
    .stMetric {background: #f7f9fb; border: 1px solid #e3e9ef; border-radius: 10px; padding: 10px 14px;}
    .stMetric label {color: #4a5a6a;}
    div[data-testid="stExpander"] {border: 1px solid #e3e9ef; border-radius: 10px;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Datos (cacheados)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Cargando datos y resolviendo el modelo…")
def cargar_todo() -> dict:
    datos = dm.cargar_datos()
    candidatos = pf.cargar_candidatos()
    contexto = pf.cargar_contexto()
    calidad = dm.tabla_calidad(datos)
    canales = pf.cargar_canales()
    resultados = pf.calcular_resultados(candidatos=candidatos, canales=canales)
    return {
        "datos": datos,
        "candidatos": candidatos,
        "contexto": contexto,
        "calidad": calidad,
        "canales": canales,
        "resultados": resultados,
    }


@st.cache_data(show_spinner=False)
def cargar_resumen_json() -> dict:
    ruta = ROOT / "data" / "processed" / "resumen_ejecutivo.json"
    if ruta.exists():
        return json.loads(ruta.read_text(encoding="utf-8"))
    return {}


# ---------------------------------------------------------------------------
# Formato
# ---------------------------------------------------------------------------
def money(x: float) -> str:
    return f"US$ {x:,.0f}"


def num(x: float) -> str:
    return f"{x:,.0f}"


def millones(x: float) -> str:
    return f"{x/1_000_000:,.2f} M"


def pct(x: float) -> str:
    return f"{x:.1f}%"


def tabla_portafolio_visible(df: pd.DataFrame) -> pd.DataFrame:
    columnas = {
        "titulo": "Título",
        "tecnica": "Técnica",
        "genero": "Género",
        "pais": "País",
        "region": "Región",
        "idioma": "Idioma",
        "minutos": "Min.",
        "costo_central": "Costo central",
        "costo_max": "Costo máx.",
        "audiencia": "Audiencia",
        "valor_cultural": "Cultural",
        "viabilidad": "Viabilidad",
        "score_base": "Score",
    }
    salida = df[list(columnas)].rename(columns=columnas).copy()
    for col in ["Costo central", "Costo máx."]:
        salida[col] = salida[col].map(money)
    for col in ["Audiencia"]:
        salida[col] = salida[col].map(num)
    for col in ["Cultural", "Viabilidad"]:
        salida[col] = salida[col].map(lambda x: f"{x:.0f}")
    salida["Score"] = salida["Score"].map(lambda x: f"{x:.1f}")
    salida["Min."] = salida["Min."].map(lambda x: f"{x:.0f}")
    return salida


def metricas_columnas(ev: dict, presupuesto_total: float = pf.PRESUPUESTO_TOTAL):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Títulos", f"{ev['n_titulos']}")
    c2.metric("Animación / acción real", f"{ev['n_animacion']} / {ev['n_accion_real']}")
    c3.metric("Costo total máximo", money(ev["costo_total_max"]))
    c4.metric(
        f"Holgura vs. US$ {presupuesto_total / 1_000_000:.1f}M",
        money(presupuesto_total - ev["costo_total_max"]),
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Audiencia base", num(ev["audiencia_base"]))
    c2.metric("Alcance ajustado por riesgo", num(ev["alcance_ajustado_riesgo"]))
    c3.metric("Valor cultural", f"{ev['valor_cultural_promedio']:.1f}")
    c4.metric("Viabilidad", f"{ev['viabilidad_promedio']:.1f}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Géneros", f"{ev['n_generos']}")
    c2.metric("Países", f"{ev['n_paises']}")
    c3.metric("Idiomas", f"{ev['n_idiomas']}")
    c4.metric("Regiones", f"{ev['n_regiones']}")


# ---------------------------------------------------------------------------
# Figuras Plotly
# ---------------------------------------------------------------------------
def layout(fig, titulo: str | None = None, altura: int = 380):
    fig.update_layout(
        template="plotly_white",
        height=altura,
        margin=dict(l=10, r=10, t=50 if titulo else 20, b=10),
        title=dict(text=titulo, x=0.01, xanchor="left", font=dict(size=15, color=AZUL)) if titulo else None,
        font=dict(family="Segoe UI, Arial", size=12, color="#333333"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        colorway=[AZUL, TEAL, NARANJA, ORO, GRIS],
    )
    return fig


def fig_presupuesto(ev: dict) -> go.Figure:
    central = ev["costo_produccion_central"]
    maximo = ev["costo_produccion_max"]
    promo = ev["promocion"]
    total = ev["costo_total_max"]
    contingencia = maximo - central

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Costo central", x=["Central", "Máximo", "Máx. + promo"], y=[central, central, central], marker_color=AZUL))
    fig.add_trace(go.Bar(name="Reserva (central → máximo)", x=["Central", "Máximo", "Máx. + promo"], y=[0, contingencia, contingencia], marker_color=ORO))
    fig.add_trace(go.Bar(name="Promoción", x=["Central", "Máximo", "Máx. + promo"], y=[0, 0, promo], marker_color=NARANJA))
    fig.add_hline(y=pf.PRESUPUESTO_TOTAL, line_dash="dash", line_color=ROJO, annotation_text="Presupuesto US$4,00M", annotation_position="top right")
    fig.update_layout(barmode="stack", yaxis_title="US$", yaxis_tickformat="$,.0f")
    return layout(fig, "Costo del portafolio vs. presupuesto", 400)


def fig_portafolio_audiencia(sel: pd.DataFrame) -> go.Figure:
    tabla = sel.sort_values("audiencia", ascending=True).copy()
    fig = px.bar(
        tabla,
        x="audiencia",
        y="titulo",
        color="tecnica",
        orientation="h",
        color_discrete_map=COLOR_TECNICA,
        labels={"audiencia": "Audiencia", "titulo": "", "tecnica": "Técnica"},
    )
    fig.update_layout(xaxis_tickformat=",.0f", yaxis=dict(tickfont=dict(size=10)))
    return layout(fig, "Audiencia por título", 520)


def fig_diversidad(sel: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for i, (col, etiqueta, color) in enumerate([("region", "Región", AZUL), ("genero", "Género", TEAL), ("pais", "País", ORO)]):
        t = sel[col].value_counts().sort_values()
        fig.add_trace(
            go.Bar(
                x=t.values,
                y=t.index,
                orientation="h",
                name=etiqueta,
                marker_color=color,
                xaxis=f"x{i+1}",
                yaxis=f"y{i+1}",
            )
        )
    fig.update_layout(
        grid=dict(rows=1, columns=3, pattern="independent"),
        xaxis=dict(domain=[0.0, 0.26], title="Región", dtick=1),
        yaxis=dict(domain=[0, 1]),
        xaxis2=dict(domain=[0.39, 0.63], title="Género", dtick=1),
        yaxis2=dict(domain=[0, 1], anchor="x2"),
        xaxis3=dict(domain=[0.76, 1.0], title="País", dtick=1),
        yaxis3=dict(domain=[0, 1], anchor="x3"),
        showlegend=False,
    )
    return layout(fig, "Diversidad del portafolio", 420)


def fig_canal(canales: pd.DataFrame) -> go.Figure:
    t = canales.sort_values("alcance_ajustado_riesgo", ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Alcance bruto", y=t["canal"], x=t["alcance_bruto"], orientation="h", marker_color="#d9dee5"))
    fig.add_trace(go.Bar(name="Alcance ajustado por riesgo", y=t["canal"], x=t["alcance_ajustado_riesgo"], orientation="h", marker_color=TEAL))
    fig.update_layout(barmode="group", xaxis_title="Personas", xaxis_tickformat=",.0f")
    return layout(fig, "Canal: alcance bruto vs. ajustado por riesgo", 420)


def fig_break_even(sens: dict, tasa_actual: float | None = None) -> go.Figure:
    t = sens["tabla"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t["tasa_exito_objetivo"] * 100, y=t["alcance_ajustado_objetivo"], mode="lines", name="Plataforma propia", line=dict(color=TEAL, width=3)))
    fig.add_hline(y=sens["riesgo_referencia"], line_dash="dash", line_color=NARANJA, annotation_text="Distribución internacional", annotation_position="bottom right")
    fig.add_vline(x=sens["punto_quiebre"] * 100, line_dash="dash", line_color=ROJO, annotation_text=f"Quiebre {sens['punto_quiebre']*100:.1f}%", annotation_position="top")
    if tasa_actual is not None:
        fig.add_vline(x=tasa_actual * 100, line_dash="dot", line_color=AZUL, annotation_text=f"Actual {tasa_actual*100:.0f}%", annotation_position="top left")
    fig.update_layout(xaxis_title="Tasa de éxito de plataforma propia (%)", yaxis_title="Alcance ajustado", yaxis_tickformat=",.0f")
    return layout(fig, "Punto de quiebre de la tasa de éxito", 420)


def fig_sensibilidad_presupuesto(tabla: pd.DataFrame) -> go.Figure:
    t = tabla[tabla["factible"]].copy()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t["presupuesto_total"] / 1e6, y=t["audiencia_base"] / 1e6, mode="lines+markers", name="Audiencia (M)", line=dict(color=TEAL, width=3)))
    fig.add_vline(x=4.0, line_dash="dash", line_color=ROJO, annotation_text="Caso US$4M", annotation_position="top")
    fig.update_layout(xaxis_title="Presupuesto total (US$ M)", yaxis_title="Audiencia (M)")
    return layout(fig, "Presupuesto vs. audiencia: retornos que se aplanan", 400)


def fig_sensibilidad_pesos(tabla: pd.DataFrame) -> go.Figure:
    t = tabla[tabla["factible"]].copy()
    fig = px.scatter(
        t,
        x="audiencia_base",
        y="valor_cultural_promedio",
        size="viabilidad_promedio",
        color="escenario",
        text="etiqueta",
        labels={
            "audiencia_base": "Audiencia",
            "valor_cultural_promedio": "Valor cultural",
            "viabilidad_promedio": "Viabilidad",
            "escenario": "Escenario",
        },
        color_discrete_sequence=[AZUL, TEAL, NARANJA, ORO, GRIS],
    )
    fig.update_traces(textposition="top center", textfont_size=9)
    fig.update_layout(xaxis_tickformat=",.0f")
    return layout(fig, "Sensibilidad a los pesos: cambia el balance, no la estrategia", 430)


def fig_sobrecosto(tabla: pd.DataFrame) -> go.Figure:
    colores = [TEAL if dentro else ROJO for dentro in tabla["dentro_presupuesto"]]
    fig = go.Figure(
        go.Bar(
            x=tabla["sobrecosto_pct"].map(lambda x: f"{x:.1f}%"),
            y=tabla["costo_total_ajustado"],
            marker_color=colores,
            text=tabla["costo_total_ajustado"].map(lambda x: f"US${x/1e6:.2f}M"),
            textposition="outside",
        )
    )
    fig.add_hline(y=pf.PRESUPUESTO_TOTAL, line_dash="dash", line_color=ROJO, annotation_text="Presupuesto US$4,00M", annotation_position="top right")
    fig.update_layout(yaxis_title="Costo total", yaxis_tickformat="$,.0f", xaxis_title="Sobrecosto")
    return layout(fig, "Sobrecosto: la holgura es de solo 1,5%", 400)


def fig_catalogo_rating(contexto: dict) -> go.Figure:
    t = contexto["comparacion_confiable"].copy()
    fig = px.bar(
        t,
        x="tipo",
        y="rating_mediana",
        color="tipo",
        text="rating_mediana",
        color_discrete_sequence=[GRIS, TEAL],
        labels={"tipo": "", "rating_mediana": "Rating mediano", "titulos": "Títulos"},
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(yaxis_range=[0, 9], showlegend=False)
    return layout(fig, "Rating mediano: animación vs. no animación (≥50 votos)", 380)


def fig_catalogo_region(contexto: dict) -> go.Figure:
    t = contexto["por_region"].sort_values("participacion", ascending=True)
    fig = px.bar(
        t,
        x="participacion",
        y="region",
        orientation="h",
        color="region",
        color_discrete_sequence=[NARANJA if r == "América Latina" else AZUL_CLARO for r in t["region"]],
        labels={"participacion": "Participación (%)", "region": ""},
    )
    fig.update_traces(texttemplate="%{x:.1f}%", textposition="outside")
    fig.update_layout(showlegend=False, xaxis_range=[0, max(t["participacion"]) * 1.18])
    return layout(fig, "La animación del catálogo está concentrada", 380)


def fig_animacion_generos(contexto: dict) -> go.Figure:
    total_anim = len(contexto["animacion"])
    t = contexto["generos"].copy()
    t = t[t["genero"] != "Animation"].head(10).copy()
    t["pct_titulos"] = t["titulos"] / total_anim * 100
    t = t.sort_values("pct_titulos", ascending=True)
    colores = [NARANJA if g in ("Kids", "Family") else TEAL for g in t["genero"]]
    fig = go.Figure(
        go.Bar(
            x=t["pct_titulos"],
            y=t["genero_es"],
            orientation="h",
            marker_color=colores,
            text=t.apply(lambda r: f"{r['pct_titulos']:.1f}% ({int(r['titulos']):,})", axis=1),
            textposition="outside",
        )
    )
    fig.update_layout(
        xaxis_title="% de títulos animados originales con ese género",
        xaxis_range=[0, max(t["pct_titulos"]) * 1.25],
        showlegend=False,
    )
    return layout(fig, "Animación ≠ público infantil (62,1% no es Infantil ni Familia)", 380)


def fig_costo_tipo(candidatos: pd.DataFrame) -> go.Figure:
    t = candidatos[["tipo_candidato", "costo_central"]].copy()
    fig = px.box(
        t,
        x="tipo_candidato",
        y="costo_central",
        color="tipo_candidato",
        log_y=True,
        color_discrete_sequence=[TEAL, NARANJA],
        labels={"tipo_candidato": "", "costo_central": "Costo central (log)"},
    )
    fig.update_layout(showlegend=False, yaxis_tickformat="$,.0f")
    return layout(fig, "Costo: corto nuevo vs. título de catálogo", 400)


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
try:
    todo = cargar_todo()
except Exception as exc:  # pragma: no cover
    st.error(f"No se pudieron cargar los datos: {exc}")
    st.stop()

candidatos = todo["candidatos"]
contexto = todo["contexto"]
calidad = todo["calidad"]
canales = todo["canales"]
res = todo["resultados"]
sel = res["seleccion_base"]
ev = res["evaluacion_base"]

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🎬 G03")
    st.caption("Animación y cortometrajes · EFT Data Visualization")
    st.markdown("---")
    st.markdown("**Audiencia objetivo**")
    st.markdown("Dirección creativa / programación")
    st.markdown("**Decisión**")
    st.markdown("15 proyectos · US$ 4.000.000 · 12 meses")
    st.markdown("**Recomendación**")
    st.success(f"{ev['n_animacion']} animados + {ev['n_accion_real']} acción real\n\nPlataforma propia")
    st.markdown("---")
    st.markdown("**Etiquetas de datos**")
    st.caption("🟦 Original · 🟨 Transformado · 🟧 Simulado")
    st.caption("Audiencia, cultura, viabilidad y canales son SIM. No son pronósticos de ingresos.")
    st.markdown("---")
    st.caption("Fuente: caso G03 y catálogo audiovisual 2.0. Elaboración propia.")

# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title("Caso G03 — Animación y cortometrajes")
st.markdown(
    "**¿Qué 15 proyectos producir y por qué canal distribuirlos?** "
    "Un ejercicio de decisión con presupuesto vinculante, cuotas de diversidad e incertidumbre simulada."
)

tabs = st.tabs(
    [
        "Resumen ejecutivo",
        "Contexto del catálogo",
        "Explorador de candidatos",
        "Constructor de portafolio",
        "Escenarios y sensibilidades",
        "Método y límites",
    ]
)

# ===========================================================================
# TAB 1 — RESUMEN
# ===========================================================================
with tabs[0]:
    st.subheader("La recomendación en una mirada")
    st.success(
        f"Producir **15 cortos nuevos** ({ev['n_animacion']} animados y {ev['n_accion_real']} de acción real) "
        f"y distribuirlos por **plataforma propia**. Costo total máximo **{money(ev['costo_total_max'])}**, "
        f"holgura **{money(pf.PRESUPUESTO_TOTAL - ev['costo_total_max'])}**. "
        f"Alcance ajustado por riesgo: **{num(ev['alcance_ajustado_riesgo'])}**."
    )

    metricas_columnas(ev)

    c1, c2 = st.columns([1.15, 1])
    with c1:
        st.plotly_chart(fig_presupuesto(ev), width="stretch", key="res_presupuesto")
    with c2:
        st.plotly_chart(fig_canal(res["canales_fijos"]), width="stretch", key="res_canal")

    st.markdown("### Portafolio seleccionado")
    st.dataframe(tabla_portafolio_visible(sel), width="stretch", hide_index=True)

    st.download_button(
        "Descargar portafolio (CSV)",
        data=sel.to_csv(index=False).encode("utf-8-sig"),
        file_name="portafolio_G03.csv",
        mime="text/csv",
    )

    st.info(
        "**Cómo leer el costo:** el escenario central es US$ 2,42 M; el máximo es US$ 3,39 M. "
        "La diferencia es una reserva de contingencia, no un gasto seguro. "
        "El total con promoción deja solo 1,5% de holgura: el presupuesto es vinculante."
    )

# ===========================================================================
# TAB 2 — CONTEXTO
# ===========================================================================
with tabs[1]:
    st.subheader("Por qué animación: evidencia del catálogo original")
    st.markdown(
        "El catálogo tiene **31.991 títulos originales** (excluyendo los 480 cortos ficticios). "
        "La animación tiene mejor rating mediano, pero está concentrada en Asia-Pacífico y Norteamérica. "
        "Eso justifica producir animación nueva y diversa, no comprar adaptaciones caras."
    )

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(fig_catalogo_rating(contexto), width="stretch", key="ctx_rating")
    with c2:
        st.plotly_chart(fig_catalogo_region(contexto), width="stretch", key="ctx_region")

    st.plotly_chart(fig_animacion_generos(contexto), width="stretch", key="ctx_generos_anim")
    st.caption(
        "Advertencia metodológica del brief: animación no equivale a público infantil. "
        "De 4.069 títulos animados originales, solo 14,9% incluye Infantil (Kids) y 28,0% Familia; "
        "el 62,1% restante corresponde a géneros como Comedia, Sci-Fi/Fantasía, Acción/Aventura y Drama."
    )

    c1, c2 = st.columns([1.1, 1])
    with c1:
        st.plotly_chart(fig_costo_tipo(candidatos), width="stretch", key="ctx_costo")
    with c2:
        st.markdown("### Reglas de interpretación y datos que no se mezclan")
        st.markdown(
            """
            - **880 proyectos** = 480 cortos ficticios + 400 títulos del catálogo.
            - **No es el catálogo de Netflix**; los originales son una muestra de **1.000 títulos/año y tipo**.
            - **Años artificiales** en los cortos: 30 por año entre 2010 y 2025.
            - **Faltante no es cero**: presupuesto y recaudación nulos no son US$ 0.
            - **Rating y popularidad ≠ visualizaciones** ni demanda real.
            - **Idioma original ≠ doblaje**; **país de producción ≠ derechos ni rodaje**.
            """
        )
        st.metric("Mediana corto nuevo", money(candidatos[candidatos["es_corto"]]["costo_central"].median()))
        st.metric("Mediana título de catálogo", money(candidatos[candidatos["es_ancla"]]["costo_central"].median()))

    with st.expander("Ver tabla de calidad de datos"):
        st.dataframe(calidad, width="stretch", hide_index=True)

    with st.expander("Ver comparación completa de ratings"):
        st.dataframe(
            contexto["comparacion"].merge(
                contexto["comparacion_confiable"],
                on=["es_animacion", "tipo"],
                suffixes=(" (todos)", " (≥50 votos)"),
            ),
            width="stretch",
            hide_index=True,
        )

# ===========================================================================
# TAB 3 — CANDIDATOS
# ===========================================================================
with tabs[2]:
    st.subheader("Explorador de los 480 cortos nuevos")
    st.caption("Los 400 títulos de catálogo no se mezclan en la base: se evalúan como estrategia alternativa en la pestaña de escenarios.")

    base = candidatos[candidatos["es_corto"]].copy()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        tecnicas = st.multiselect("Técnica", sorted(base["tecnica"].unique()), default=sorted(base["tecnica"].unique()))
    with c2:
        regiones = st.multiselect("Región", sorted(base["region"].unique()), default=sorted(base["region"].unique()))
    with c3:
        generos = st.multiselect("Género principal", sorted(base["genero"].unique()))
    with c4:
        idiomas = st.multiselect("Idioma", sorted(base["idioma"].unique()))

    costo_min, costo_max = float(base["costo_central"].min()), float(base["costo_central"].max())
    aud_min, aud_max = float(base["audiencia"].min()), float(base["audiencia"].max())
    c1, c2 = st.columns(2)
    with c1:
        rango_costo = st.slider("Costo central (US$)", costo_min, costo_max, (costo_min, costo_max), step=10_000.0)
    with c2:
        rango_aud = st.slider("Audiencia", aud_min, aud_max, (aud_min, aud_max), step=5_000.0)

    filtrado = base[
        base["tecnica"].isin(tecnicas)
        & base["region"].isin(regiones)
        & base["costo_central"].between(*rango_costo)
        & base["audiencia"].between(*rango_aud)
    ].copy()
    if generos:
        filtrado = filtrado[filtrado["genero"].isin(generos)]
    if idiomas:
        filtrado = filtrado[filtrado["idioma"].isin(idiomas)]

    st.markdown(f"**{len(filtrado):,} candidatos** cumplen los filtros.")

    if filtrado.empty:
        st.warning("No hay candidatos con esos filtros. Amplía el rango o quita algún filtro.")
    else:
        fig = px.scatter(
            filtrado,
            x="costo_central",
            y="audiencia",
            color="tecnica",
            color_discrete_map=COLOR_TECNICA,
            hover_name="titulo",
            hover_data=["genero", "pais", "region", "idioma", "valor_cultural", "viabilidad", "score_base"],
            log_x=True,
            labels={
                "costo_central": "Costo central (log)",
                "audiencia": "Audiencia",
                "tecnica": "Técnica",
                "score_base": "Score",
            },
        )
        seleccionados = filtrado[filtrado["contenido_id"].isin(sel["contenido_id"])]
        fig.add_trace(
            go.Scatter(
                x=seleccionados["costo_central"],
                y=seleccionados["audiencia"],
                mode="markers",
                marker=dict(size=15, color="rgba(0,0,0,0)", line=dict(color=AZUL, width=2)),
                name="Seleccionados",
                hovertext=seleccionados["titulo"],
                hoverinfo="text",
            )
        )
        fig.update_layout(xaxis_tickformat="$,.0f", yaxis_tickformat=",.0f")
        st.plotly_chart(layout(fig, "Costo vs. audiencia (círculos azules = portafolio base)", 520), width="stretch", key="cand_scatter")

        columnas = ["titulo", "tecnica", "genero", "pais", "region", "idioma", "costo_central", "costo_max", "audiencia", "valor_cultural", "viabilidad", "score_base"]
        tabla = filtrado.sort_values("score_base", ascending=False)[columnas].rename(
            columns={
                "titulo": "Título", "tecnica": "Técnica", "genero": "Género", "pais": "País",
                "region": "Región", "idioma": "Idioma", "costo_central": "Costo central",
                "costo_max": "Costo máx.", "audiencia": "Audiencia", "valor_cultural": "Cultural",
                "viabilidad": "Viabilidad", "score_base": "Score",
            }
        )
        st.dataframe(tabla.head(100), width="stretch", hide_index=True)
        st.download_button(
            "Descargar candidatos filtrados (CSV)",
            data=filtrado.to_csv(index=False).encode("utf-8-sig"),
            file_name="candidatos_filtrados_G03.csv",
            mime="text/csv",
        )

# ===========================================================================
# TAB 4 — CONSTRUCTOR
# ===========================================================================
with tabs[3]:
    st.subheader("Construye tu propio portafolio")
    st.caption("El modelo se resuelve con MILP. Si no hay solución, el dashboard te dice qué restricción ajustar.")

    with st.form("constructor"):
        c1, c2, c3 = st.columns(3)
        with c1:
            presupuesto_total = st.number_input("Presupuesto total (US$)", min_value=2_000_000, max_value=8_000_000, value=4_000_000, step=100_000)
            canal = st.selectbox("Canal", canales["canal_simulado"].tolist(), index=canales["canal_simulado"].tolist().index(pf.CANAL_BASE))
            n_titulos = st.number_input("Número de títulos", min_value=5, max_value=30, value=15, step=1)
        with c2:
            w_aud = st.slider("Peso audiencia", 0, 100, 45, 5)
            w_cul = st.slider("Peso valor cultural", 0, 100, 30, 5)
            w_via = st.slider("Peso viabilidad", 0, 100, 25, 5)
            st.caption(f"Se normalizan a 100%: {w_aud}/{w_cul}/{w_via}")
        with c3:
            anim_min = st.slider("Mínimo animados", 0, 20, 6, 1)
            anim_max = st.slider("Máximo animados", 0, 20, 10, 1)
            max_genero = st.number_input("Máx. por género", 1, 10, 2, 1)
            max_pais = st.number_input("Máx. por país", 1, 10, 2, 1)
            max_idioma = st.number_input("Máx. por idioma", 1, 15, 4, 1)
            max_region = st.number_input("Máx. por región", 1, 7, 4, 1)

        incluir_ancla = st.checkbox(
            "Incluir 1 ancla de catálogo confiable (≥50 votos)",
            value=False,
            help="Si se activa, el modelo exige exactamente 1 título de catálogo con al menos 50 votos y 14 cortos nuevos.",
        )
        enviado = st.form_submit_button("Resolver portafolio", type="primary")

    if enviado:
        suma_pesos = w_aud + w_cul + w_via
        if suma_pesos == 0:
            st.error("Los pesos no pueden sumar cero.")
        elif anim_min > anim_max:
            st.error("El mínimo de animados no puede superar el máximo.")
        else:
            pesos = (w_aud / suma_pesos, w_cul / suma_pesos, w_via / suma_pesos)
            canal_row = canales.set_index("canal_simulado").loc[canal]
            promo = float(canal_row["inversion_promocion_usd_SIM"])
            produccion = presupuesto_total - promo

            if produccion <= 0:
                st.error("La promoción consume todo el presupuesto. Aumenta el presupuesto o elige otro canal.")
            else:
                if incluir_ancla:
                    anclas = candidatos[(candidatos["es_ancla"]) & (candidatos["votos_numero_fuente"] >= 50)]
                    pool = pd.concat([candidatos[candidatos["es_corto"]], anclas], ignore_index=True)
                    min_ancla, max_ancla = 1, 1
                else:
                    pool = candidatos[candidatos["es_corto"]].copy()
                    min_ancla, max_ancla = None, None

                resultado = pf.seleccionar(
                    pool,
                    presupuesto_produccion=produccion,
                    pesos=pesos,
                    costo_col="costo_max",
                    n_titulos=int(n_titulos),
                    anim_min=int(anim_min),
                    anim_max=int(anim_max),
                    limites={"genero": int(max_genero), "pais": int(max_pais), "idioma": int(max_idioma), "region": int(max_region)},
                    min_ancla=min_ancla,
                    max_ancla=max_ancla,
                )
                st.session_state["custom"] = {
                    "resultado": resultado,
                    "canal": canal_row,
                    "presupuesto_total": presupuesto_total,
                    "produccion": produccion,
                    "pesos": pesos,
                    "parametros": {
                        "n_titulos": int(n_titulos),
                        "anim_min": int(anim_min),
                        "anim_max": int(anim_max),
                        "max_genero": int(max_genero),
                        "max_pais": int(max_pais),
                        "max_idioma": int(max_idioma),
                        "max_region": int(max_region),
                        "incluir_ancla": bool(incluir_ancla),
                    },
                }

    if "custom" in st.session_state:
        custom = st.session_state["custom"]
        resultado = custom["resultado"]
        if not resultado["factible"]:
            st.error(f"**Infactible:** {resultado['estado']}")
            st.markdown(
                "Prueba alguna de estas acciones:\n"
                "- Aumentar el presupuesto total.\n"
                "- Relajar las cuotas de diversidad (máx. por género/país/idioma/región).\n"
                "- Reducir el mínimo de animados o ampliar el máximo.\n"
                "- Desactivar el ancla de catálogo.\n"
                "- Reducir el número de títulos."
            )
        else:
            sel_c = resultado["seleccion"]
            ev_c = pf.evaluar_portafolio(sel_c, canal=custom["canal"])
            st.markdown("### Resultado del escenario")
            metricas_columnas(ev_c, presupuesto_total=custom["presupuesto_total"])

            c1, c2, c3 = st.columns(3)
            c1.metric("Costo total", money(ev_c["costo_total_max"]), delta=money(ev_c["costo_total_max"] - ev["costo_total_max"]))
            c2.metric("Audiencia", num(ev_c["audiencia_base"]), delta=num(ev_c["audiencia_base"] - ev["audiencia_base"]))
            c3.metric("Alcance ajustado", num(ev_c["alcance_ajustado_riesgo"]), delta=num(ev_c["alcance_ajustado_riesgo"] - ev["alcance_ajustado_riesgo"]))

            st.dataframe(tabla_portafolio_visible(sel_c), width="stretch", hide_index=True)
            c1, c2 = st.columns(2)
            with c1:
                st.plotly_chart(fig_portafolio_audiencia(sel_c), width="stretch", key="custom_audiencia")
            with c2:
                st.plotly_chart(fig_diversidad(sel_c), width="stretch", key="custom_diversidad")

            st.download_button(
                "Descargar este portafolio (CSV)",
                data=sel_c.to_csv(index=False).encode("utf-8-sig"),
                file_name="portafolio_personalizado_G03.csv",
                mime="text/csv",
            )
    else:
        st.info("Configura los parámetros y presiona **Resolver portafolio**. El resultado se compara contra el portafolio base.")

# ===========================================================================
# TAB 5 — ESCENARIOS
# ===========================================================================
with tabs[4]:
    st.subheader("Escenarios, canales y sensibilidades")

    st.markdown("### 1. Canal: mismo portafolio, distinto resultado")
    st.plotly_chart(fig_canal(res["canales_fijos"]), width="stretch", key="esc_canal")
    tabla_canales = res["canales_fijos"][
        ["canal", "promocion", "tasa_exito", "multiplicador", "alcance_bruto", "alcance_ajustado_riesgo", "costo_total_max"]
    ].rename(
        columns={
            "canal": "Canal", "promocion": "Promoción", "tasa_exito": "Tasa de éxito",
            "multiplicador": "Multiplicador", "alcance_bruto": "Alcance bruto",
            "alcance_ajustado_riesgo": "Alcance ajustado", "costo_total_max": "Costo total máx.",
        }
    )
    st.dataframe(tabla_canales, width="stretch", hide_index=True)
    st.caption(
        "Con el mismo portafolio, plataforma propia lidera el alcance ajustado por riesgo. "
        "Distribución internacional tiene más alcance bruto, pero su tasa de éxito es 21% vs. 45%."
    )

    st.markdown("### 2. ¿Qué tendría que pasar para cambiar de canal?")
    tasa = st.slider("Tasa de éxito de plataforma propia", 0.05, 0.60, 0.45, 0.01)
    riesgo_actual = ev["audiencia_base"] * 1.5 * tasa
    c1, c2, c3 = st.columns(3)
    c1.metric("Alcance ajustado propio", num(riesgo_actual))
    c2.metric("Referencia internacional", num(res["sensibilidad_tasa_exito"]["riesgo_referencia"]))
    c3.metric("Punto de quiebre", f"{res['sensibilidad_tasa_exito']['punto_quiebre']*100:.1f}%")
    st.plotly_chart(fig_break_even(res["sensibilidad_tasa_exito"], tasa_actual=tasa), width="stretch", key="esc_break")
    if tasa < res["sensibilidad_tasa_exito"]["punto_quiebre"]:
        st.warning("Con esta tasa, distribución internacional supera a plataforma propia en alcance ajustado.")
    else:
        st.success("Con esta tasa, plataforma propia sigue siendo la mejor opción en alcance ajustado.")

    st.markdown("### 3. Alternativa: ancla de catálogo")
    comp = res["comparacion_estrategias"].copy()
    st.dataframe(
        comp[["estrategia", "factible", "n_titulos", "audiencia_base", "alcance_ajustado_riesgo", "valor_cultural_promedio", "viabilidad_promedio", "costo_total_max"]].rename(
            columns={
                "estrategia": "Estrategia", "factible": "Factible", "n_titulos": "Títulos",
                "audiencia_base": "Audiencia", "alcance_ajustado_riesgo": "Alcance ajustado",
                "valor_cultural_promedio": "Cultural", "viabilidad_promedio": "Viabilidad",
                "costo_total_max": "Costo total máx.",
            }
        ),
        width="stretch",
        hide_index=True,
    )
    st.warning(
        "El ancla confiable (≥50 votos) es infactible: `Missing Link` cuesta US$ 2.952.070 máximo "
        "y los 14 cortos más baratos suman US$ 605.717; total US$ 3.557.787 > US$ 3.450.000. "
        "Solo 3 anclas permiten completar 14 cortos con cuotas y todas tienen <50 votos; la mejor es "
        "`The Island of Siliang` (11 votos), que baja la viabilidad a 59,6."
    )

    st.markdown("### 4. Sensibilidades")
    with st.expander("Presupuesto: más dinero no compra más alcance", expanded=False):
        st.plotly_chart(fig_sensibilidad_presupuesto(res["sensibilidad_presupuesto"]), width="stretch", key="esc_presupuesto")
        st.dataframe(
            res["sensibilidad_presupuesto"][["presupuesto_total", "factible", "costo_produccion_max", "audiencia_base", "valor_cultural_promedio", "viabilidad_promedio"]].rename(
                columns={
                    "presupuesto_total": "Presupuesto total", "factible": "Factible",
                    "costo_produccion_max": "Costo prod. máx.", "audiencia_base": "Audiencia",
                    "valor_cultural_promedio": "Cultural", "viabilidad_promedio": "Viabilidad",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    with st.expander("Pesos: cambia el balance, no la estrategia", expanded=False):
        st.plotly_chart(fig_sensibilidad_pesos(res["sensibilidad_pesos"]), width="stretch", key="esc_pesos")
        st.dataframe(
            res["sensibilidad_pesos"][["escenario", "audiencia_base", "valor_cultural_promedio", "viabilidad_promedio", "coincidencia_con_base"]].rename(
                columns={
                    "escenario": "Escenario", "audiencia_base": "Audiencia",
                    "valor_cultural_promedio": "Cultural", "viabilidad_promedio": "Viabilidad",
                    "coincidencia_con_base": "Coincidencia con base (%)",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    with st.expander("Cuotas de diversidad: cuánto cuestan", expanded=False):
        con = res["sensibilidad_cuotas"]["con_cuotas"]["evaluacion"]
        sin = res["sensibilidad_cuotas"]["sin_cuotas"]["evaluacion"]
        comparacion = pd.DataFrame(
            [
                ("Audiencia", con["audiencia_base"], sin["audiencia_base"]),
                ("Géneros", con["n_generos"], sin["n_generos"]),
                ("Países", con["n_paises"], sin["n_paises"]),
                ("Idiomas", con["n_idiomas"], sin["n_idiomas"]),
                ("Regiones", con["n_regiones"], sin["n_regiones"]),
                ("Títulos LATAM", con["n_latam"], sin["n_latam"]),
                ("Cultural", con["valor_cultural_promedio"], sin["valor_cultural_promedio"]),
                ("Viabilidad", con["viabilidad_promedio"], sin["viabilidad_promedio"]),
            ],
            columns=["Indicador", "Con cuotas", "Sin cuotas"],
        )
        st.dataframe(comparacion, width="stretch", hide_index=True)
        st.caption("Quitar cuotas sube la audiencia solo 0,8%, pero reduce géneros e idiomas y concentra 6/15 en LATAM.")

    with st.expander("Sobrecosto: la holgura es de 1,5%", expanded=False):
        st.plotly_chart(fig_sobrecosto(res["sensibilidad_sobrecosto"]), width="stretch", key="esc_sobrecosto")
        st.dataframe(res["sensibilidad_sobrecosto"], width="stretch", hide_index=True)

# ===========================================================================
# TAB 6 — MÉTODO
# ===========================================================================
with tabs[5]:
    st.subheader("Método, supuestos y límites")

    st.markdown("### 1. Índice de prioridad")
    st.latex(r"S_{i,x} = 100 \times \frac{x_i - \min(x)}{\max(x) - \min(x)}")
    st.latex(r"\text{Score}_i = 0{,}45\,S_{i,\text{aud}} + 0{,}30\,S_{i,\text{cult}} + 0{,}25\,S_{i,\text{viab}}")

    st.markdown("### 2. Modelo de selección")
    st.latex(r"\max \sum_i \text{Score}_i \, y_i")
    st.markdown(
        r"""
        sujeto a:

        - $\sum_i y_i = 15$
        - $\sum_i \text{costo\_max}_i \, y_i \le 3.450.000$
        - $6 \le \sum_i \text{anim}_i \, y_i \le 10$
        - $\sum_{i \in g} y_i \le 2$ por género principal
        - $\sum_{i \in p} y_i \le 2$ por país; $\sum_{i \in l} y_i \le 4$ por idioma; $\sum_{i \in r} y_i \le 4$ por región
        - $y_i \in \{0,1\}$
        """
    )

    st.markdown("### 3. Trazabilidad de datos")
    trazabilidad = pd.DataFrame(
        [
            ("Original", "Catálogo 32.471 filas, tablas puente, dimensiones", "Se usa tal cual; `contenido_id` es llave."),
            ("Transformado", "Unión, traducción, región, normalización, portafolio", "Reglas en `src/data.py` y `src/portfolio.py`."),
            ("Estimado", "Medianas, promedios, participaciones", "Síntesis de la muestra; no parámetros poblacionales."),
            ("Simulado", "480 cortos, costos de adaptación, canales", "Etiquetado SIM; no es observación histórica."),
        ],
        columns=["Tipo", "Qué incluye", "Tratamiento"],
    )
    st.dataframe(trazabilidad, width="stretch", hide_index=True)

    st.markdown("### 4. Límites")
    limites = pd.DataFrame(
        [
            ("Métricas SIM", "No son pronóstico de ingresos", "Se declaran en tablas y gráficos."),
            ("No es catálogo de Netflix", "Muestra de 1.000 títulos/año y tipo; no representa producción mundial", "Se usa para contexto, no para market share."),
            ("Popularidad ≠ visualizaciones", "El índice de fuente no mide audiencia real de plataforma", "No se usa como demanda futura."),
            ("Idioma ≠ doblaje", "Idioma original no implica disponibilidad de doblaje", "Se declara en análisis de diversidad."),
            ("Animación ≠ infantil", "62,1% de la animación original no es Infantil ni Familia", "Portafolio cubre 9 géneros (solo 2/15 Familia)."),
            ("Costos de adaptación hipotéticos", "No hay precio de licencia real", "Se separan como escenario alternativo."),
            ("País ≠ derechos ni rodaje", "Producir en un país no habilita distribuirlo", "Región analítica, no legal."),
            ("Género principal", "Un título puede tener varios géneros", "La cuota usa el primero; se declara."),
            ("Sin estacionalidad", "No modela competencia ni calendario", "Revisar calendario antes de ejecutar."),
            ("Costo máximo no es techo", "Un sobrecosto de 2% rompe el presupuesto", "Reserva de 1,5% + monitoreo."),
            ("Pesos 45/30/25", "Son una decisión de política", "Sensibilidad de pesos."),
            ("Horizonte 12 meses", "No captura cola larga", "Se declara."),
        ],
        columns=["Limitación", "Efecto", "Mitigación"],
    )
    st.dataframe(limites, width="stretch", hide_index=True)

    st.markdown("### 5. Reproducibilidad")
    st.code(
        """python -m src.data
python -m src.portfolio
python -m src.charts
streamlit run dashboard/app.py""",
        language="bash",
    )
    st.markdown(
        "El modelo es determinista (MILP con HiGHS). Los resultados se exportan a `data/processed/` "
        "y el resumen ejecutivo a `resumen_ejecutivo.json`."
    )

    with st.expander("Ver resumen ejecutivo JSON"):
        st.json(cargar_resumen_json())
