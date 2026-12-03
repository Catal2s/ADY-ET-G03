"""
Gráficos estáticos para el notebook y el informe PDF.

Todas las funciones guardan un PNG en images/ y devuelven la ruta.
Los datos llegan desde src.portfolio y src.data; este módulo no decide nada,
solo visualiza los resultados del modelo.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

try:
    from . import portfolio as pf
except ImportError:  # pragma: no cover
    import portfolio as pf  # type: ignore

BASE_DIR = Path(__file__).resolve().parents[1]
IMAGES_DIR = BASE_DIR / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Paleta sobria para un informe ejecutivo
AZUL = "#1f3b57"
AZUL_CLARO = "#6c8ea4"
TEAL = "#2a9d8f"
NARANJA = "#e76f51"
ORO = "#e9c46a"
GRIS = "#8d99ae"
GRIS_CLARO = "#d9dee5"
ROJO = "#c1121f"
VERDE = "#2a9d8f"

PALETA_TECNICA = {"Animación": TEAL, "Acción real": ORO}
PALETA_CANAL = [AZUL, TEAL, NARANJA, ORO, GRIS]


def _guardar(fig, nombre: str) -> Path:
    ruta = IMAGES_DIR / f"{nombre}.png"
    fig.savefig(ruta, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def _millones(x, _pos=None):
    return f"{x/1_000_000:.1f}M"


def _millones2(x, _pos=None):
    return f"{x/1_000_000:.2f}M"


def _miles(x, _pos=None):
    return f"{x/1_000:.0f}k"


def _moneda_m(x, _pos=None):
    return f"US${x/1_000_000:.2f}M"


def _estilo(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=GRIS_CLARO, linewidth=0.8, alpha=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#333333", labelsize=9)


def _titulo(fig, titulo: str, subtitulo: str | None = None):
    # Separación fija en pulgadas respecto al alto de la figura para evitar solapamientos.
    h = fig.get_figheight()
    y_sub = 1.02
    y_tit = y_sub + (0.28 / h if subtitulo else 0.0)
    fig.text(
        0.01,
        y_tit,
        titulo,
        ha="left",
        va="bottom",
        fontsize=13.5,
        fontweight="bold",
        color=AZUL,
        parse_math=False,
    )
    if subtitulo:
        fig.text(
            0.01,
            y_sub,
            subtitulo,
            ha="left",
            va="bottom",
            fontsize=9.6,
            color="#555555",
            parse_math=False,
        )


def _fuente(fig, texto: str | None = None, original: bool = False):
    if texto is None:
        if original:
            texto = (
                "Fuente: elaboración propia con catálogo audiovisual 2.0 "
                "(31.991 títulos originales; excluye los 480 cortos ficticios)."
            )
        else:
            texto = (
                "Fuente: elaboración propia con datos del caso G03. "
                "Audiencia, valor cultural y viabilidad son SIM (simulados)."
            )
    y_pie = -0.18 / fig.get_figheight()
    fig.text(0.01, y_pie, texto, ha="left", va="top", fontsize=8, color="#666666", parse_math=False)


# ---------------------------------------------------------------------------
# Contexto del catálogo
# ---------------------------------------------------------------------------
def grafico_catalogo_rating(contexto: dict) -> Path:
    comp = contexto["comparacion"].copy()
    conf = contexto["comparacion_confiable"].copy()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    for ax, tabla, titulo in [
        (axes[0], comp, "Títulos con rating informado (> 0)"),
        (axes[1], conf, "Solo títulos con ≥ 50 votos"),
    ]:
        tabla = tabla.sort_values("es_animacion")
        colores = [GRIS if not v else TEAL for v in tabla["es_animacion"]]
        barras = ax.bar(tabla["tipo"], tabla["rating_mediana"], color=colores, width=0.55)
        for barra, (_, fila) in zip(barras, tabla.iterrows()):
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                barra.get_height() + 0.08,
                f"{fila['rating_mediana']:.1f}\n(n={int(fila['titulos']):,})",
                ha="center",
                va="bottom",
                fontsize=9,
                color="#333333",
            )
        ax.set_ylim(0, 9.2)
        ax.set_title(titulo, fontsize=11, color=AZUL, loc="left")
        ax.set_ylabel("Rating mediano de la fuente")
        _estilo(ax)

    _titulo(
        fig,
        "La animación no rinde peor: tiene mejor rating mediano",
        "Catálogo original (31.991 títulos). El rating 0 se excluye: no es una calificación. No mide demanda futura ni ingresos.",
    )
    _fuente(fig, original=True)
    return _guardar(fig, "01_catalogo_rating")


def grafico_catalogo_region(contexto: dict) -> Path:
    tabla = contexto["por_region"].copy()
    tabla = tabla[tabla["participacion"] >= 0.2].sort_values("participacion")
    colores = [NARANJA if r == "América Latina" else AZUL_CLARO for r in tabla["region"]]

    fig, ax = plt.subplots(figsize=(9.5, 4.6), constrained_layout=True)
    barras = ax.barh(tabla["region"], tabla["participacion"], color=colores, height=0.6)
    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        ax.text(
            barra.get_width() + 0.8,
            barra.get_y() + barra.get_height() / 2,
            f"{fila['participacion']:.1f}%  ({int(fila['titulos']):,})",
            va="center",
            fontsize=9,
            color="#333333",
        )
    ax.set_xlim(0, 66)
    ax.set_xlabel("Participación de los títulos de animación originales (%)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    _estilo(ax)
    _titulo(
        fig,
        "La animación del catálogo está concentrada en Asia-Pacífico y Norteamérica",
        "4.069 títulos de animación originales; América Latina representa solo 1,2%.",
    )
    _fuente(fig, original=True)
    return _guardar(fig, "02_catalogo_region")


def grafico_catalogo_pais(contexto: dict) -> Path:
    tabla = contexto["por_pais"].head(10).sort_values("participacion")
    colores = [NARANJA if p in ("Japón", "Estados Unidos") else AZUL_CLARO for p in tabla["pais_es"]]

    fig, ax = plt.subplots(figsize=(9.5, 4.8), constrained_layout=True)
    barras = ax.barh(tabla["pais_es"], tabla["participacion"], color=colores, height=0.62)
    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        ax.text(
            barra.get_width() + 0.7,
            barra.get_y() + barra.get_height() / 2,
            f"{fila['participacion']:.1f}%  ({int(fila['titulos']):,})",
            va="center",
            fontsize=9,
            color="#333333",
        )
    ax.set_xlim(0, 54)
    ax.set_xlabel("Participación de los títulos de animación originales (%)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    _estilo(ax)
    _titulo(
        fig,
        "Japón y Estados Unidos concentran casi 70% de la animación del catálogo",
        "Top 10 países de producción principal. La muestra no representa la producción mundial absoluta.",
    )
    _fuente(fig, original=True)
    return _guardar(fig, "03_catalogo_pais")


def grafico_costo_tipo(candidatos: pd.DataFrame) -> Path:
    cortos = candidatos[candidatos["es_corto"]]["costo_central"].dropna()
    anclas = candidatos[candidatos["es_ancla"]]["costo_central"].dropna()

    fig, ax = plt.subplots(figsize=(8.8, 4.7), constrained_layout=True)
    datos = [cortos, anclas]
    etiquetas = ["Corto nuevo\n(480)", "Título de catálogo\n(400)"]
    bp = ax.boxplot(
        datos,
        tick_labels=etiquetas,
        patch_artist=True,
        widths=0.42,
        medianprops=dict(color=AZUL, linewidth=2),
        flierprops=dict(marker="o", markersize=3, markerfacecolor=GRIS, markeredgecolor="none", alpha=0.5),
    )
    for parche, color in zip(bp["boxes"], [TEAL, NARANJA]):
        parche.set_facecolor(color)
        parche.set_alpha(0.85)
    ax.set_yscale("log")
    ax.set_ylim(cortos.min() * 0.6, anclas.max() * 2.2)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_moneda_m))
    ax.set_ylabel("Costo central simulado (escala log)")
    ax.annotate(
        f"Mediana\nUS${cortos.median()/1000:,.0f}k",
        xy=(1.22, cortos.median()),
        xytext=(1.34, cortos.median()),
        ha="left",
        va="center",
        fontsize=9,
        color=AZUL,
        fontweight="bold",
        arrowprops=dict(arrowstyle="-", color=AZUL, lw=1.0),
    )
    ax.annotate(
        f"Mediana\nUS${anclas.median()/1_000_000:,.2f}M",
        xy=(1.78, anclas.median()),
        xytext=(1.66, anclas.median()),
        ha="right",
        va="center",
        fontsize=9,
        color=ROJO,
        fontweight="bold",
        arrowprops=dict(arrowstyle="-", color=ROJO, lw=1.0),
    )
    _estilo(ax)
    _titulo(
        fig,
        "Un título de catálogo cuesta casi 40 veces más que un corto nuevo",
        "Costo central simulado. Los 400 títulos de catálogo no son 400 proyectos nuevos: ya existen.",
    )
    _fuente(fig)
    return _guardar(fig, "04_costo_tipo")


# ---------------------------------------------------------------------------
# Portafolio
# ---------------------------------------------------------------------------
def grafico_dispersion(candidatos: pd.DataFrame, seleccion: pd.DataFrame) -> Path:
    base = candidatos[candidatos["es_corto"]].copy()
    fig, ax = plt.subplots(figsize=(10.4, 5.4), constrained_layout=True)

    for tecnica, color in PALETA_TECNICA.items():
        sub = base[base["tecnica"] == tecnica]
        ax.scatter(
            sub["costo_central"],
            sub["audiencia"],
            s=28,
            alpha=0.45,
            color=color,
            edgecolor="white",
            linewidth=0.3,
            label=f"{tecnica} (n={len(sub)})",
        )

    ax.scatter(
        seleccion["costo_central"],
        seleccion["audiencia"],
        s=130,
        facecolor="none",
        edgecolor=AZUL,
        linewidth=1.6,
        label="Portafolio seleccionado (15)",
        zorder=5,
    )
    # Etiquetar los 5 títulos de mayor audiencia ordenados de izq. a der. sin solapamiento
    top5 = seleccion.nlargest(5, "audiencia").sort_values("costo_central")
    offsets = [
        (-8, 18, "right"),
        (-10, -24, "right"),
        (0, 22, "center"),
        (10, -26, "left"),
        (8, 16, "left"),
    ]
    for (_, fila), (dx, dy, ha) in zip(top5.iterrows(), offsets):
        ax.annotate(
            fila["titulo"].split(" - ")[0][:26],
            (fila["costo_central"], fila["audiencia"]),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=7.6,
            color=AZUL,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#d7e0e8", alpha=0.92),
            arrowprops=dict(arrowstyle="-", color="#6c8ea4", lw=0.8),
        )

    ax.set_xscale("log")
    ticks_x = [20_000, 50_000, 100_000, 200_000, 400_000]
    ax.set_xticks(ticks_x)
    ax.set_xticklabels([f"US${t//1000}k" for t in ticks_x])
    ax.xaxis.set_minor_formatter(mtick.NullFormatter())
    ax.set_ylim(0, 365_000)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_miles))
    ax.set_xlabel("Costo central simulado (escala log)")
    ax.set_ylabel("Audiencia proyectada a 12 meses")
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor="white", edgecolor="#e3e9ef")
    _estilo(ax)
    _titulo(
        fig,
        "El portafolio combina eficiencia y diversidad, no solo audiencia",
        "480 cortos nuevos. Los círculos azules son los 15 elegidos por el modelo MILP.",
    )
    _fuente(fig)
    return _guardar(fig, "05_dispersion_costo_audiencia")


def grafico_presupuesto(evaluacion: dict, presupuesto_total: float = pf.PRESUPUESTO_TOTAL) -> Path:
    central = evaluacion["costo_produccion_central"]
    maximo = evaluacion["costo_produccion_max"]
    promo = evaluacion["promocion"]
    total = evaluacion["costo_total_max"]
    contingencia = maximo - central

    fig, ax = plt.subplots(figsize=(9.2, 4.9), constrained_layout=True)
    x = [0, 1, 2]
    ax.bar(x[0], central, color=AZUL, width=0.52, label="Costo central")
    ax.bar(x[1], central, color=AZUL, width=0.52)
    ax.bar(x[1], contingencia, bottom=central, color=ORO, width=0.52, label="Reserva (central → máximo)")
    ax.bar(x[2], central, color=AZUL, width=0.52)
    ax.bar(x[2], contingencia, bottom=central, color=ORO, width=0.52)
    ax.bar(x[2], promo, bottom=maximo, color=NARANJA, width=0.52, label="Promoción")

    ax.axhline(presupuesto_total, color=ROJO, linestyle="--", linewidth=1.4)
    ax.text(
        0.65,
        presupuesto_total + 70_000,
        "Presupuesto límite: US$4,00M",
        color=ROJO,
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="bottom",
        parse_math=False,
    )

    etiquetas = [
        f"Central\nUS${central/1e6:.2f}M",
        f"Máximo\nUS${maximo/1e6:.2f}M",
        f"Máximo + promo\nUS${total/1e6:.2f}M",
    ]
    offsets_y = [80_000, 80_000, 110_000]
    for xi, etiqueta, valor, dy in zip(x, etiquetas, [central, maximo, total], offsets_y):
        ax.text(
            xi,
            valor + dy,
            etiqueta,
            ha="center",
            va="bottom",
            fontsize=9,
            color=AZUL,
            fontweight="bold",
            parse_math=False,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(["Producción\ncentral", "Producción\nmáxima", "Máximo +\npromoción"])
    ax.set_ylim(0, 4.75e6)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_moneda_m))
    ax.set_ylabel("US$ millones")
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    _estilo(ax)
    _titulo(
        fig,
        "Incluso con costos máximos, el portafolio cabe en US$4M",
        f"Holgura de US$ {presupuesto_total - total:,.0f}. La reserva entre costo central y máximo es US$ {contingencia:,.0f}.".replace(",", "."),
    )
    _fuente(fig)
    return _guardar(fig, "06_presupuesto")


def grafico_portafolio_audiencia(seleccion: pd.DataFrame) -> Path:
    from matplotlib.patches import Patch

    tabla = seleccion.sort_values("audiencia", ascending=True).copy()
    colores = [PALETA_TECNICA.get(t, GRIS) for t in tabla["tecnica"]]

    fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    barras = ax.barh(tabla["titulo"].str.slice(0, 42), tabla["audiencia"], color=colores, height=0.7)
    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        ax.text(
            barra.get_width() + 4000,
            barra.get_y() + barra.get_height() / 2,
            f"{fila['audiencia']/1e3:,.0f}k",
            va="center",
            fontsize=8,
            color="#333333",
        )
    ax.set_xlim(0, tabla["audiencia"].max() * 1.18)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(_miles))
    ax.set_xlabel("Audiencia proyectada a 12 meses")
    n_anim = int((tabla["tecnica"] == "Animación").sum())
    n_real = len(tabla) - n_anim
    leyenda = [
        Patch(facecolor=TEAL, label=f"Animación ({n_anim})"),
        Patch(facecolor=ORO, label=f"Acción real ({n_real})"),
    ]
    ax.legend(handles=leyenda, loc="lower right", fontsize=8.5, frameon=True, facecolor="white", edgecolor="#e3e9ef")
    _estilo(ax)
    _titulo(
        fig,
        f"Los 15 títulos seleccionados: {n_anim} animados y {n_real} de acción real",
        "Ordenados por audiencia simulada. La selección no es el top 15 de audiencia: cumple cuotas de diversidad y presupuesto.",
    )
    _fuente(fig)
    return _guardar(fig, "07_portafolio_audiencia")


def grafico_diversidad(seleccion: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.7), constrained_layout=True)

    config = [
        ("region", "Región", AZUL),
        ("genero", "Género principal", TEAL),
        ("pais", "País", ORO),
    ]
    for ax, (col, titulo, color) in zip(axes, config):
        tabla = seleccion[col].value_counts().sort_values()
        ax.barh(tabla.index, tabla.values, color=color, height=0.62)
        for i, (nombre, valor) in enumerate(tabla.items()):
            ax.text(valor + 0.08, i, str(valor), va="center", fontsize=9, color="#333333")
        ax.set_title(titulo, fontsize=11, color=AZUL, loc="left")
        ax.set_xlim(0, max(3, tabla.max() + 1))
        ax.xaxis.set_major_locator(mtick.MaxNLocator(integer=True))
        _estilo(ax)

    _titulo(
        fig,
        "Diversidad del portafolio: 5 regiones, 9 géneros y 11 países",
        "Máximo 2 por género principal, 2 por país, 4 por idioma y 4 por región; 6 a 10 títulos animados.",
    )
    _fuente(fig)
    return _guardar(fig, "08_diversidad")


# ---------------------------------------------------------------------------
# Canales y escenarios
# ---------------------------------------------------------------------------
def grafico_canal(canales_fijos: pd.DataFrame) -> Path:
    tabla = canales_fijos.sort_values("alcance_ajustado_riesgo").copy()
    y = np.arange(len(tabla))
    ancho = 0.36

    fig, ax = plt.subplots(figsize=(10.2, 5.0), constrained_layout=True)
    ax.barh(y + ancho / 2, tabla["alcance_bruto"], height=ancho, color=GRIS_CLARO, label="Alcance bruto")
    ax.barh(y - ancho / 2, tabla["alcance_ajustado_riesgo"], height=ancho, color=TEAL, label="Alcance ajustado por riesgo")

    for i, (_, fila) in enumerate(tabla.iterrows()):
        ax.text(fila["alcance_bruto"] + 60_000, i + ancho / 2, f"{fila['alcance_bruto']/1e6:.2f}M", va="center", fontsize=8)
        ax.text(
            fila["alcance_ajustado_riesgo"] + 60_000,
            i - ancho / 2,
            f"{fila['alcance_ajustado_riesgo']/1e6:.2f}M",
            va="center",
            fontsize=8,
            color=AZUL,
            fontweight="bold",
        )

    ax.set_yticks(y)
    ax.set_yticklabels(tabla["canal"])
    ax.set_xlim(0, tabla["alcance_bruto"].max() * 1.18)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(_millones))
    ax.set_xlabel("Personas alcanzadas (millones)")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    _estilo(ax)
    _titulo(
        fig,
        "Plataforma propia gana en alcance ajustado por riesgo",
        "Mismo portafolio de 15 títulos. El alcance bruto no incorpora la probabilidad de éxito del canal.",
    )
    _fuente(fig)
    return _guardar(fig, "09_canal")


def grafico_break_even(sensibilidad: dict) -> Path:
    tabla = sensibilidad["tabla"]
    base = sensibilidad["tasa_base_objetivo"]
    quiebre = sensibilidad["punto_quiebre"]
    referencia = sensibilidad["riesgo_referencia"]

    fig, ax = plt.subplots(figsize=(9.4, 4.8), constrained_layout=True)
    ax.plot(
        tabla["tasa_exito_objetivo"] * 100,
        tabla["alcance_ajustado_objetivo"],
        color=TEAL,
        linewidth=2.2,
        label="Plataforma propia",
    )
    ax.axhline(referencia, color=NARANJA, linestyle="--", linewidth=1.6, label="Distribución internacional")
    ax.axvline(base * 100, color=AZUL, linestyle=":", linewidth=1.4)
    ax.axvline(quiebre * 100, color=ROJO, linestyle="--", linewidth=1.4)

    ax.text(base * 100 + 0.8, referencia * 1.08, f"Base {base*100:.0f}%", color=AZUL, fontsize=9)
    ax.text(quiebre * 100 + 0.8, referencia * 0.55, f"Quiebre {quiebre*100:.1f}%", color=ROJO, fontsize=9, fontweight="bold")
    ax.fill_between(
        tabla["tasa_exito_objetivo"] * 100,
        0,
        tabla["alcance_ajustado_objetivo"],
        where=tabla["tasa_exito_objetivo"] < quiebre,
        color=ROJO,
        alpha=0.08,
    )

    ax.set_xlim(5, 60)
    ax.set_ylim(0, max(tabla["alcance_ajustado_objetivo"].max(), referencia) * 1.2)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_millones))
    ax.set_xlabel("Tasa de éxito de plataforma propia (%)")
    ax.set_ylabel("Alcance ajustado por riesgo")
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    _estilo(ax)
    _titulo(
        fig,
        f"La recomendación cambia solo si la tasa de éxito propia cae bajo {quiebre*100:.1f}%",
        "Con 45% de éxito, plataforma propia casi duplica el alcance ajustado de distribución internacional.",
    )
    _fuente(fig)
    return _guardar(fig, "10_break_even")


def grafico_ancla(comparacion: pd.DataFrame) -> Path:
    base = comparacion[comparacion["estrategia"] == "15 cortos nuevos"].iloc[0]
    ancla = comparacion[comparacion["estrategia"].str.contains("pocos votos")].iloc[0]

    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), constrained_layout=True, gridspec_kw={"width_ratios": [1.1, 1]})

    ax = axes[0]
    x = np.arange(2)
    ax.bar(x, [base["audiencia_base"], ancla["audiencia_base"]], color=[TEAL, NARANJA], width=0.55)
    for xi, valor in zip(x, [base["audiencia_base"], ancla["audiencia_base"]]):
        ax.text(xi, valor + 60_000, f"{valor/1e6:.2f}M", ha="center", va="bottom", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["15 cortos\nnuevos", "1 ancla + 14\ncortos"])
    ax.set_ylim(0, 5.2e6)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_millones))
    ax.set_ylabel("Audiencia proyectada")
    ax.set_title("Audiencia", loc="left", fontsize=11, color=AZUL)
    _estilo(ax)

    ax = axes[1]
    categorias = ["Valor cultural", "Viabilidad"]
    x = np.arange(2)
    ax.bar(x - 0.18, [base["valor_cultural_promedio"], base["viabilidad_promedio"]], width=0.34, color=TEAL, label="15 cortos")
    ax.bar(x + 0.18, [ancla["valor_cultural_promedio"], ancla["viabilidad_promedio"]], width=0.34, color=NARANJA, label="1 ancla + 14 cortos")
    for xi, valor in zip(x - 0.18, [base["valor_cultural_promedio"], base["viabilidad_promedio"]]):
        ax.text(xi, valor + 1.5, f"{valor:.1f}", ha="center", fontsize=9)
    for xi, valor in zip(x + 0.18, [ancla["valor_cultural_promedio"], ancla["viabilidad_promedio"]]):
        ax.text(xi, valor + 1.5, f"{valor:.1f}", ha="center", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(categorias)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Índice promedio (0-100)")
    ax.set_title("Calidad y viabilidad", loc="left", fontsize=11, color=AZUL)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=2)
    _estilo(ax)

    _titulo(
        fig,
        "El ancla barata reduce audiencia y viabilidad",
        "Ancla confiable (≥50 votos) es infactible; solo 3 anclas permiten completar 14 cortos y todas tienen <50 votos.",
    )
    _fuente(fig)
    return _guardar(fig, "11_ancla")


# ---------------------------------------------------------------------------
# Sensibilidades
# ---------------------------------------------------------------------------
def grafico_sensibilidad_presupuesto(tabla: pd.DataFrame) -> Path:
    datos = tabla[tabla["factible"]].copy()
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.5), constrained_layout=True)

    ax = axes[0]
    ax.plot(datos["presupuesto_total"] / 1e6, datos["audiencia_base"] / 1e6, marker="o", color=TEAL, linewidth=2)
    ax.axvline(4.0, color=ROJO, linestyle="--", linewidth=1.2)
    ax.text(4.03, datos["audiencia_base"].min() / 1e6, "Caso: US$4M", color=ROJO, fontsize=8)
    ax.set_xlabel("Presupuesto total (US$ millones)")
    ax.set_ylabel("Audiencia (millones)")
    ax.set_title("Audiencia", loc="left", fontsize=11, color=AZUL)
    _estilo(ax)

    ax = axes[1]
    ax.plot(datos["presupuesto_total"] / 1e6, datos["valor_cultural_promedio"], marker="o", color=ORO, linewidth=2, label="Valor cultural")
    ax.plot(datos["presupuesto_total"] / 1e6, datos["viabilidad_promedio"], marker="s", color=AZUL, linewidth=2, label="Viabilidad")
    ax.axvline(4.0, color=ROJO, linestyle="--", linewidth=1.2)
    ax.set_xlabel("Presupuesto total (US$ millones)")
    ax.set_ylabel("Índice promedio (0-100)")
    ax.set_title("Calidad y viabilidad", loc="left", fontsize=11, color=AZUL)
    ax.legend(fontsize=8, frameon=False)
    _estilo(ax)

    _titulo(
        fig,
        "Más presupuesto no compra más alcance: las cuotas y los 15 títulos son el límite",
        "A partir de US$4,5M el portafolio se satura; el costo máximo seleccionado deja de subir.",
    )
    _fuente(fig)
    return _guardar(fig, "12_sensibilidad_presupuesto")


def grafico_sensibilidad_pesos(tabla: pd.DataFrame) -> Path:
    datos = tabla[tabla["factible"]].copy().sort_values("audiencia_base")
    fig, ax = plt.subplots(figsize=(9.6, 5.1), constrained_layout=True)

    tamaños = (datos["viabilidad_promedio"] - 40) * 8
    colores = [AZUL if e == "base" else GRIS for e in datos["escenario"]]
    ax.scatter(datos["audiencia_base"] / 1e6, datos["valor_cultural_promedio"], s=tamaños, color=colores, alpha=0.8, edgecolor="white", linewidth=1)

    for _, fila in datos.iterrows():
        ax.annotate(
            fila["etiqueta"],
            (fila["audiencia_base"] / 1e6, fila["valor_cultural_promedio"]),
            xytext=(8, 6),
            textcoords="offset points",
            fontsize=8,
            color=AZUL if fila["escenario"] == "base" else "#555555",
            fontweight="bold" if fila["escenario"] == "base" else "normal",
        )

    ax.set_xlabel("Audiencia proyectada (millones)")
    ax.set_ylabel("Valor cultural promedio (0-100)")
    ax.set_xlim(datos["audiencia_base"].min() / 1e6 - 0.15, datos["audiencia_base"].max() / 1e6 + 0.25)
    ax.set_ylim(datos["valor_cultural_promedio"].min() - 2, datos["valor_cultural_promedio"].max() + 2)
    _estilo(ax)
    _titulo(
        fig,
        "Los pesos cambian el balance, no la estrategia de 15 cortos",
        "Cada burbuja es un portafolio óptimo; tamaño = viabilidad promedio. La coincidencia con la base va de 53% a 100%.",
    )
    _fuente(fig)
    return _guardar(fig, "13_sensibilidad_pesos")


def grafico_sobrecosto(tabla: pd.DataFrame, presupuesto_total: float = pf.PRESUPUESTO_TOTAL) -> Path:
    fig, ax = plt.subplots(figsize=(9.2, 4.6), constrained_layout=True)
    colores = [TEAL if dentro else ROJO for dentro in tabla["dentro_presupuesto"]]
    etiquetas_x = tabla["sobrecosto_pct"].map(lambda v: f"{v:.1f}%")
    barras = ax.bar(etiquetas_x, tabla["costo_total_ajustado"], color=colores, width=0.6)
    ax.axhline(presupuesto_total, color=ROJO, linestyle="--", linewidth=1.3)
    ax.text(
        0.0,
        presupuesto_total + 160_000,
        "Presupuesto límite: US$4,00M",
        ha="left",
        va="bottom",
        fontsize=9,
        fontweight="bold",
        color=ROJO,
        parse_math=False,
    )
    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + 45_000,
            f"{fila['costo_total_ajustado']/1e6:.2f}M",
            ha="center",
            fontsize=8,
            color="#333333",
        )
    ax.set_ylim(0, 4.95e6)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(_moneda_m))
    ax.set_ylabel("Costo total con promoción")
    ax.set_xlabel("Sobrecosto sobre el costo máximo simulado")
    _estilo(ax)
    _titulo(
        fig,
        "La holgura es de solo 1,5%: un sobrecosto de 2% rompe el presupuesto",
        "El costo máximo ya es pesimista, pero no es un techo físico. La reserva es US$ 57.512.",
    )
    _fuente(fig)
    return _guardar(fig, "14_sobrecosto")


def grafico_calidad(catalogo: pd.DataFrame) -> Path:
    campos = {
        "Presupuesto": catalogo["presupuesto_usd_fuente"].isna().mean() * 100,
        "Recaudación": catalogo["recaudacion_usd_fuente"].isna().mean() * 100,
        "Rating": catalogo["voto_promedio_fuente"].isna().mean() * 100,
        "País principal": catalogo["pais_principal_referencia"].isna().mean() * 100,
        "Duración": catalogo["minutos_duracion"].isna().mean() * 100,
        "Idioma original": catalogo["idioma_original_fuente"].isna().mean() * 100,
    }
    tabla = pd.Series(campos).sort_values()

    fig, ax = plt.subplots(figsize=(9.2, 4.2), constrained_layout=True)
    barras = ax.barh(tabla.index, tabla.values, color=[NARANJA if v > 20 else AZUL_CLARO for v in tabla.values], height=0.6)
    for barra, valor in zip(barras, tabla.values):
        ax.text(barra.get_width() + 0.6, barra.get_y() + barra.get_height() / 2, f"{valor:.1f}%", va="center", fontsize=9)
    ax.set_xlim(0, max(tabla.max() * 1.2, 25))
    ax.set_xlabel("Porcentaje de filas sin dato en el catálogo (%)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    _estilo(ax)
    _titulo(
        fig,
        "Los faltantes se tratan como 'sin dato', no como cero",
        "Rellenar presupuesto o recaudación con 0 habría creado falsos ceros y sesgado cualquier cálculo financiero.",
    )
    _fuente(fig, texto="Fuente: elaboración propia con catálogo audiovisual 2.0 (32.471 filas). Los nulos no se imputan como cero.")
    return _guardar(fig, "15_calidad")


def grafico_animacion_generos(contexto: dict) -> Path:
    """Demuestra que animación no equivale a público infantil (advertencia del brief)."""
    total_anim = len(contexto["animacion"])
    tabla = contexto["generos"].copy()
    tabla = tabla[tabla["genero"] != "Animation"].head(10).copy()
    tabla["pct_titulos"] = tabla["titulos"] / total_anim * 100
    tabla = tabla.sort_values("pct_titulos", ascending=True)

    colores = [
        NARANJA if g in ("Kids", "Family") else TEAL
        for g in tabla["genero"]
    ]

    fig, ax = plt.subplots(figsize=(9.6, 4.7), constrained_layout=True)
    barras = ax.barh(tabla["genero_es"], tabla["pct_titulos"], color=colores, height=0.62)
    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        ax.text(
            barra.get_width() + 0.8,
            barra.get_y() + barra.get_height() / 2,
            f"{fila['pct_titulos']:.1f}%  ({int(fila['titulos']):,})",
            va="center",
            fontsize=8.8,
            color="#333333",
        )
    ax.set_xlim(0, max(tabla["pct_titulos"].max() * 1.24, 56))
    ax.set_xlabel("Porcentaje de títulos de animación originales con ese género (%)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    _estilo(ax)
    _titulo(
        fig,
        "Animación no equivale a público infantil: 62,1% no es Infantil ni Familia",
        f"Co-ocurrencia de géneros en {total_anim:,} títulos animados originales (un título puede tener más de un género).".replace(",", "."),
    )
    _fuente(fig, original=True)
    return _guardar(fig, "16_animacion_generos")


# ---------------------------------------------------------------------------
# Generación completa
# ---------------------------------------------------------------------------
def generar_todos(resultados: dict, contexto: dict) -> dict[str, Path]:
    """Genera todos los PNG usados por el informe y el notebook."""
    seleccion = resultados["seleccion_base"]
    candidatos = resultados["candidatos"]
    catalogo = pf.data_mod.cargar_datos()["catalogo"]

    rutas = {
        "catalogo_rating": grafico_catalogo_rating(contexto),
        "catalogo_region": grafico_catalogo_region(contexto),
        "catalogo_pais": grafico_catalogo_pais(contexto),
        "costo_tipo": grafico_costo_tipo(candidatos),
        "dispersion": grafico_dispersion(candidatos, seleccion),
        "presupuesto": grafico_presupuesto(resultados["evaluacion_base"]),
        "portafolio_audiencia": grafico_portafolio_audiencia(seleccion),
        "diversidad": grafico_diversidad(seleccion),
        "canal": grafico_canal(resultados["canales_fijos"]),
        "break_even": grafico_break_even(resultados["sensibilidad_tasa_exito"]),
        "ancla": grafico_ancla(resultados["comparacion_estrategias"]),
        "sensibilidad_presupuesto": grafico_sensibilidad_presupuesto(resultados["sensibilidad_presupuesto"]),
        "sensibilidad_pesos": grafico_sensibilidad_pesos(resultados["sensibilidad_pesos"]),
        "sobrecosto": grafico_sobrecosto(resultados["sensibilidad_sobrecosto"]),
        "calidad": grafico_calidad(catalogo),
        "animacion_generos": grafico_animacion_generos(contexto),
    }
    return rutas


if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    resultados = pf.calcular_resultados()
    contexto = pf.cargar_contexto()
    rutas = generar_todos(resultados, contexto)
    print("Gráficos generados:")
    for nombre, ruta in rutas.items():
        print(f"- {nombre}: {ruta}")
