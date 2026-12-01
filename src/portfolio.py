"""
Modelo de decisión para el caso G03: animación y cortometrajes.

Contiene:
- selección de portafolio con programación entera mixta (MILP);
- evaluación de costo, audiencia, valor cultural, viabilidad y diversidad;
- escenarios de canal, estrategia con ancla de catálogo, sensibilidad de
  presupuesto, pesos, tasa de éxito y sobrecosto;
- exportación de resultados para notebook, dashboard e informe.

Supuestos centrales (declarados en el informe):
- Presupuesto total: US$ 4.000.000 (dato del caso).
- Costeo pesimista: se usa costo_max_SIM para no agotar el presupuesto.
- 15 títulos nuevos; 6 a 10 animados.
- Máximo 2 por género principal, 2 por país, 4 por idioma y 4 por región.
- Audiencia, valor cultural, viabilidad y canales son SIM (simulados).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

try:  # permite ejecutar como paquete o como script
    from . import data as data_mod
except ImportError:  # pragma: no cover
    import data as data_mod  # type: ignore

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# ---------------------------------------------------------------------------
# Parámetros del caso
# ---------------------------------------------------------------------------
PRESUPUESTO_TOTAL = 4_000_000
N_TITULOS = 15
PESOS_BASE = (0.45, 0.30, 0.25)  # audiencia, cultura, viabilidad
ANIMACION_MIN = 6
ANIMACION_MAX = 10
LIMITES_BASE = {"genero": 2, "pais": 2, "idioma": 4, "region": 4}
CANAL_BASE = "Plataforma propia"

ETIQUETAS_PESOS = {
    "base": "Base 45/30/25",
    "audiencia": "Audiencia 60/20/20",
    "cultura": "Cultura 20/55/25",
    "viabilidad": "Viabilidad 20/25/55",
    "equilibrado": "Equilibrado 1/3",
}


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
def cargar_candidatos() -> pd.DataFrame:
    """Devuelve los 880 candidatos G03 ya integrados y puntuados."""
    datos = data_mod.cargar_datos()
    return data_mod.construir_candidatos(datos)


def cargar_canales() -> pd.DataFrame:
    """Devuelve los 5 escenarios de canal simulados."""
    return data_mod.cargar_datos()["canales"].copy()


def cargar_contexto() -> dict[str, pd.DataFrame]:
    """Contexto del catálogo original (sin proyectos ficticios)."""
    return data_mod.construir_contexto_catalogo(data_mod.cargar_datos())


def cargar_calidad() -> pd.DataFrame:
    """Tabla de hallazgos de calidad de datos."""
    return data_mod.tabla_calidad(data_mod.cargar_datos())


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def _score(df: pd.DataFrame, pesos: tuple[float, float, float]) -> np.ndarray:
    w_aud, w_cul, w_via = pesos
    return (
        w_aud * df["score_audiencia"].astype(float)
        + w_cul * df["score_cultural"].astype(float)
        + w_via * df["score_viabilidad"].astype(float)
    ).to_numpy()


def _construir_restricciones(
    df: pd.DataFrame,
    presupuesto_produccion: float,
    costo_col: str,
    n_titulos: int,
    anim_min: int,
    anim_max: int,
    limites: dict[str, int] | None,
    min_ancla: int | None,
    max_ancla: int | None,
) -> LinearConstraint:
    n = len(df)
    A: list[np.ndarray] = []
    lb: list[float] = []
    ub: list[float] = []

    # 1) Exactamente n_titulos
    A.append(np.ones(n))
    lb.append(float(n_titulos))
    ub.append(float(n_titulos))

    # 2) Presupuesto de producción (costeo pesimista por defecto)
    A.append(df[costo_col].astype(float).to_numpy())
    lb.append(0.0)
    ub.append(float(presupuesto_produccion))

    # 3) Mezcla de técnica: mínimo y máximo de animación
    A.append(df["es_animacion"].astype(float).to_numpy())
    lb.append(float(anim_min))
    ub.append(float(anim_max))

    # 4) Estrategia con ancla de catálogo (opcional)
    if max_ancla is not None:
        A.append(df["es_ancla"].astype(float).to_numpy())
        lb.append(float(min_ancla or 0))
        ub.append(float(max_ancla))

    # 5) Cuotas de diversidad
    if limites:
        for col, maximo in limites.items():
            for valor in df[col].dropna().unique():
                A.append(df[col].eq(valor).astype(float).to_numpy())
                lb.append(0.0)
                ub.append(float(maximo))

    return LinearConstraint(
        np.vstack(A).astype(float),
        np.asarray(lb, dtype=float),
        np.asarray(ub, dtype=float),
    )


def seleccionar(
    df: pd.DataFrame,
    presupuesto_produccion: float,
    pesos: tuple[float, float, float] = PESOS_BASE,
    costo_col: str = "costo_max",
    n_titulos: int = N_TITULOS,
    anim_min: int = ANIMACION_MIN,
    anim_max: int = ANIMACION_MAX,
    limites: dict[str, int] | None = LIMITES_BASE,
    min_ancla: int | None = None,
    max_ancla: int | None = None,
    time_limit: int = 60,
) -> dict:
    """
    Resuelve la selección óptima de títulos.

    Devuelve un diccionario con:
    - factible: bool
    - estado: mensaje del solver
    - seleccion: DataFrame seleccionado (vacío si infactible)
    - objetivo: valor del índice de prioridad
    - pesos, presupuesto_produccion, costo_col
    """
    df = df.reset_index(drop=True).copy()
    if df.empty:
        return {
            "factible": False,
            "estado": "Sin candidatos",
            "seleccion": df,
            "objetivo": np.nan,
            "pesos": pesos,
            "presupuesto_produccion": presupuesto_produccion,
            "costo_col": costo_col,
        }

    restricciones = _construir_restricciones(
        df=df,
        presupuesto_produccion=presupuesto_produccion,
        costo_col=costo_col,
        n_titulos=n_titulos,
        anim_min=anim_min,
        anim_max=anim_max,
        limites=limites,
        min_ancla=min_ancla,
        max_ancla=max_ancla,
    )
    score = _score(df, pesos)

    resultado = milp(
        c=-score,
        integrality=np.ones(len(df)),
        bounds=Bounds(0, 1),
        constraints=restricciones,
        options={"time_limit": time_limit, "mip_rel_gap": 0.0},
    )

    factible = bool(resultado.x is not None and resultado.status == 0)
    if not factible:
        return {
            "factible": False,
            "estado": str(resultado.message),
            "seleccion": df.iloc[0:0].copy(),
            "objetivo": np.nan,
            "pesos": pesos,
            "presupuesto_produccion": presupuesto_produccion,
            "costo_col": costo_col,
        }

    mascara = resultado.x > 0.5
    seleccion = df.loc[mascara].copy()
    seleccion["score_escenario"] = score[mascara]
    seleccion = seleccion.sort_values("score_escenario", ascending=False).reset_index(drop=True)

    return {
        "factible": True,
        "estado": str(resultado.message),
        "seleccion": seleccion,
        "objetivo": float(-resultado.fun),
        "pesos": pesos,
        "presupuesto_produccion": presupuesto_produccion,
        "costo_col": costo_col,
    }


# ---------------------------------------------------------------------------
# Evaluación
# ---------------------------------------------------------------------------
def evaluar_portafolio(
    seleccion: pd.DataFrame,
    canal: pd.Series | dict | None = None,
    promo: float | None = None,
    multiplicador: float | None = None,
    tasa_exito: float | None = None,
) -> dict:
    """
    Calcula los indicadores del portafolio seleccionado.

    Si se entrega un canal, usa su inversión, multiplicador y tasa de éxito.
    También permite pasar esos valores directamente para sensibilidades.
    """
    if seleccion is None or seleccion.empty:
        return {"factible": False}

    if isinstance(canal, pd.Series):
        canal = canal.to_dict()
    canal = canal or {}

    promo = float(
        promo
        if promo is not None
        else canal.get("inversion_promocion_usd_SIM", 0.0)
    )
    multiplicador = float(
        multiplicador
        if multiplicador is not None
        else canal.get("multiplicador_audiencia_SIM", 1.0)
    )
    tasa_exito = float(
        tasa_exito
        if tasa_exito is not None
        else canal.get("tasa_exito_base_SIM", 1.0)
    )

    n = len(seleccion)
    audiencia = float(seleccion["audiencia"].sum())
    costo_central = float(seleccion["costo_central"].sum())
    costo_min = float(seleccion["costo_min"].sum())
    costo_max = float(seleccion["costo_max"].sum())
    total_max = costo_max + promo

    alcance_bruto = audiencia * multiplicador
    alcance_riesgo = alcance_bruto * tasa_exito

    regiones = seleccion["region"].value_counts(normalize=True)
    indice_diversidad_region = float(1 - (regiones**2).sum()) if len(regiones) else 0.0

    return {
        "factible": True,
        "n_titulos": n,
        "n_animacion": int(seleccion["es_animacion"].sum()),
        "n_accion_real": int(n - seleccion["es_animacion"].sum()),
        "pct_animacion": float(seleccion["es_animacion"].mean() * 100),
        "n_generos": int(seleccion["genero"].nunique()),
        "n_paises": int(seleccion["pais"].nunique()),
        "n_idiomas": int(seleccion["idioma"].nunique()),
        "n_regiones": int(seleccion["region"].nunique()),
        "n_latam": int(seleccion["region"].eq("América Latina").sum()),
        "n_asia": int(seleccion["region"].eq("Asia-Pacífico").sum()),
        "n_europa": int(seleccion["region"].eq("Europa").sum()),
        "n_africa": int(seleccion["region"].eq("Medio Oriente y África").sum()),
        "n_norteamerica": int(seleccion["region"].eq("Norteamérica").sum()),
        "indice_diversidad_region": indice_diversidad_region,
        "costo_produccion_central": costo_central,
        "costo_produccion_min": costo_min,
        "costo_produccion_max": costo_max,
        "promocion": promo,
        "costo_total_max": total_max,
        "audiencia_base": audiencia,
        "multiplicador": multiplicador,
        "tasa_exito": tasa_exito,
        "alcance_bruto": alcance_bruto,
        "alcance_ajustado_riesgo": alcance_riesgo,
        "costo_por_mil_alcance_riesgo": (
            total_max / (alcance_riesgo / 1000) if alcance_riesgo > 0 else np.nan
        ),
        "valor_cultural_promedio": float(seleccion["valor_cultural"].mean()),
        "viabilidad_promedio": float(seleccion["viabilidad"].mean()),
        "score_promedio": float(seleccion["score_base"].mean()),
        "minutos_totales": float(seleccion["minutos"].sum()),
    }


def resumen_dimension(seleccion: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Conteo y participación por género, país, idioma o región."""
    tabla = (
        seleccion.groupby(columna)
        .agg(titulos=("contenido_id", "size"), audiencia=("audiencia", "sum"))
        .reset_index()
        .sort_values(["titulos", "audiencia"], ascending=False)
    )
    tabla["participacion_pct"] = tabla["titulos"] / len(seleccion) * 100
    return tabla


def tabla_portafolio(seleccion: pd.DataFrame) -> pd.DataFrame:
    """Tabla legible para el informe y el dashboard."""
    columnas = [
        "contenido_id",
        "titulo",
        "tipo_candidato",
        "tecnica",
        "genero",
        "pais",
        "region",
        "idioma",
        "minutos",
        "costo_central",
        "costo_min",
        "costo_max",
        "audiencia",
        "valor_cultural",
        "viabilidad",
        "score_base",
    ]
    salida = seleccion[columnas].copy()
    salida["participacion_audiencia_pct"] = (
        salida["audiencia"] / salida["audiencia"].sum() * 100
    )
    return salida.sort_values("score_base", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Escenarios de canal
# ---------------------------------------------------------------------------
def escenarios_canal(
    candidatos: pd.DataFrame,
    canales: pd.DataFrame | None = None,
    presupuesto_total: float = PRESUPUESTO_TOTAL,
    pesos: tuple[float, float, float] = PESOS_BASE,
    costo_col: str = "costo_max",
    optimizar: bool = True,
    portafolio_fijo: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Compara los canales.

    optimizar=True: reoptimiza el portafolio para cada canal (decisión conjunta).
    optimizar=False: aplica cada canal al mismo portafolio (efecto puro del canal).
    """
    if canales is None:
        canales = cargar_canales()

    filas = []
    for canal in canales.to_dict("records"):
        promo = float(canal["inversion_promocion_usd_SIM"])
        if optimizar:
            res = seleccionar(
                candidatos,
                presupuesto_produccion=presupuesto_total - promo,
                pesos=pesos,
                costo_col=costo_col,
            )
            if not res["factible"]:
                filas.append(
                    {
                        "canal": canal["canal_simulado"],
                        "factible": False,
                        "motivo": res["estado"],
                        "promocion": promo,
                    }
                )
                continue
            seleccion = res["seleccion"]
        else:
            if portafolio_fijo is None:
                raise ValueError("Debe entregar portafolio_fijo cuando optimizar=False")
            seleccion = portafolio_fijo

        evaluacion = evaluar_portafolio(seleccion, canal=canal)
        filas.append(
            {
                "canal": canal["canal_simulado"],
                "factible": True,
                "promocion": promo,
                "tasa_exito": canal["tasa_exito_base_SIM"],
                "multiplicador": canal["multiplicador_audiencia_SIM"],
                **evaluacion,
            }
        )

    tabla = pd.DataFrame(filas)
    if "alcance_ajustado_riesgo" in tabla.columns:
        tabla = tabla.sort_values("alcance_ajustado_riesgo", ascending=False)
    return tabla.reset_index(drop=True)


def canales_portafolio_fijo(
    portafolio: pd.DataFrame,
    canales: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Aplica todos los canales al mismo portafolio, para aislar el efecto canal."""
    return escenarios_canal(
        candidatos=portafolio,
        canales=canales,
        optimizar=False,
        portafolio_fijo=portafolio,
    )


# ---------------------------------------------------------------------------
# Estrategia alternativa: ancla de catálogo
# ---------------------------------------------------------------------------
def escenarios_ancla(
    candidatos: pd.DataFrame,
    presupuesto_produccion: float,
    pesos: tuple[float, float, float] = PESOS_BASE,
    costo_col: str = "costo_max",
) -> dict:
    """
    Compara la estrategia base (solo cortos nuevos) con una estrategia de
    "ancla": incluir 1 título de catálogo y 14 cortos.

    Se evalúan dos variantes:
    - ancla confiable: exige >= 50 votos en la fuente (evidencia mínima).
    - cualquier ancla: permite también títulos con pocos votos (riesgo alto).
    """
    cortos = candidatos[candidatos["es_corto"]].copy()
    anclas = candidatos[candidatos["es_ancla"]].copy()
    anclas_confiables = anclas[anclas["votos_numero_fuente"].fillna(0) >= 50]

    base = seleccionar(
        cortos, presupuesto_produccion, pesos=pesos, costo_col=costo_col
    )

    pool_confiable = pd.concat([cortos, anclas_confiables], ignore_index=True)
    confiable = seleccionar(
        pool_confiable,
        presupuesto_produccion,
        pesos=pesos,
        costo_col=costo_col,
        min_ancla=1,
        max_ancla=1,
    )

    pool_amplio = pd.concat([cortos, anclas], ignore_index=True)
    amplio = seleccionar(
        pool_amplio,
        presupuesto_produccion,
        pesos=pesos,
        costo_col=costo_col,
        min_ancla=1,
        max_ancla=1,
    )

    return {
        "base": base,
        "ancla_confiable": confiable,
        "ancla_cualquiera": amplio,
        "anclas_confiables_disponibles": len(anclas_confiables),
    }


# ---------------------------------------------------------------------------
# Sensibilidades
# ---------------------------------------------------------------------------
def sensibilidad_presupuesto(
    candidatos: pd.DataFrame,
    canal: pd.Series | dict | None = None,
    presupuestos_totales: Iterable[float] = (3_000_000, 3_500_000, 4_000_000, 4_500_000, 5_000_000),
    pesos: tuple[float, float, float] = PESOS_BASE,
    costo_col: str = "costo_max",
) -> pd.DataFrame:
    """Cómo cambia la selección al mover el presupuesto total."""
    if canal is None:
        canal = cargar_canales().set_index("canal_simulado").loc[CANAL_BASE]
    promo = float(canal["inversion_promocion_usd_SIM"])

    filas = []
    for total in presupuestos_totales:
        produccion = total - promo
        res = seleccionar(
            candidatos,
            presupuesto_produccion=produccion,
            pesos=pesos,
            costo_col=costo_col,
        )
        if not res["factible"]:
            filas.append(
                {
                    "presupuesto_total": total,
                    "presupuesto_produccion": produccion,
                    "factible": False,
                    "motivo": res["estado"],
                }
            )
            continue
        evaluacion = evaluar_portafolio(res["seleccion"], canal=canal)
        filas.append(
            {
                "presupuesto_total": total,
                "presupuesto_produccion": produccion,
                "factible": True,
                **evaluacion,
            }
        )
    return pd.DataFrame(filas)


def sensibilidad_pesos(
    candidatos: pd.DataFrame,
    presupuesto_produccion: float,
    seleccion_base: pd.DataFrame | None = None,
    costo_col: str = "costo_max",
    canal: pd.Series | dict | None = None,
) -> pd.DataFrame:
    """Cómo cambia la selección al mover el peso de audiencia, cultura y viabilidad."""
    escenarios = {
        "base": (0.45, 0.30, 0.25),
        "audiencia": (0.60, 0.20, 0.20),
        "cultura": (0.20, 0.55, 0.25),
        "viabilidad": (0.20, 0.25, 0.55),
        "equilibrado": (1 / 3, 1 / 3, 1 / 3),
    }
    ids_base = set(seleccion_base["contenido_id"]) if seleccion_base is not None else None

    filas = []
    for nombre, pesos in escenarios.items():
        res = seleccionar(
            candidatos,
            presupuesto_produccion=presupuesto_produccion,
            pesos=pesos,
            costo_col=costo_col,
        )
        if not res["factible"]:
            filas.append({"escenario": nombre, "factible": False, "motivo": res["estado"]})
            continue
        sel = res["seleccion"]
        evaluacion = evaluar_portafolio(sel, canal=canal)
        filas.append(
            {
                "escenario": nombre,
                "etiqueta": ETIQUETAS_PESOS.get(nombre, nombre),
                "peso_audiencia": pesos[0],
                "peso_cultura": pesos[1],
                "peso_viabilidad": pesos[2],
                "factible": True,
                "coincidencia_con_base": (
                    len(ids_base & set(sel["contenido_id"])) / N_TITULOS * 100
                    if ids_base is not None
                    else np.nan
                ),
                **evaluacion,
            }
        )
    return pd.DataFrame(filas)


def sensibilidad_sin_cuotas(
    candidatos: pd.DataFrame,
    presupuesto_produccion: float,
    seleccion_base: pd.DataFrame,
    pesos: tuple[float, float, float] = PESOS_BASE,
    costo_col: str = "costo_max",
    canal: pd.Series | dict | None = None,
) -> dict:
    """Compara el portafolio base con uno que maximiza alcance sin cuotas de diversidad."""
    sin_cuotas = seleccionar(
        candidatos,
        presupuesto_produccion,
        pesos=pesos,
        costo_col=costo_col,
        limites={},
    )
    return {
        "con_cuotas": {
            "seleccion": seleccion_base,
            "evaluacion": evaluar_portafolio(seleccion_base, canal=canal),
        },
        "sin_cuotas": {
            "seleccion": sin_cuotas["seleccion"],
            "evaluacion": evaluar_portafolio(sin_cuotas["seleccion"], canal=canal),
        },
        "factible_sin_cuotas": sin_cuotas["factible"],
    }


def sensibilidad_tasa_exito(
    portafolio: pd.DataFrame,
    canal_objetivo: str = "Plataforma propia",
    canal_referencia: str = "Distribución internacional",
    tasas: Iterable[float] = tuple(np.round(np.arange(0.05, 0.61, 0.01), 2)),
    canales: pd.DataFrame | None = None,
) -> dict:
    """
    Punto de quiebre de la tasa de éxito del canal objetivo frente al canal de
    referencia, manteniendo el mismo portafolio.

    Responde: ¿qué tendría que pasar para que la recomendación cambie?
    """
    if canales is None:
        canales = cargar_canales()
    canales_idx = canales.set_index("canal_simulado")

    objetivo = canales_idx.loc[canal_objetivo]
    referencia = canales_idx.loc[canal_referencia]

    audiencia = float(portafolio["audiencia"].sum())
    bruto_objetivo = audiencia * float(objetivo["multiplicador_audiencia_SIM"])
    bruto_referencia = audiencia * float(referencia["multiplicador_audiencia_SIM"])
    riesgo_referencia = bruto_referencia * float(referencia["tasa_exito_base_SIM"])

    filas = []
    for tasa in tasas:
        riesgo = bruto_objetivo * float(tasa)
        filas.append(
            {
                "tasa_exito_objetivo": float(tasa),
                "alcance_ajustado_objetivo": riesgo,
                "alcance_ajustado_referencia": riesgo_referencia,
                "diferencia": riesgo - riesgo_referencia,
            }
        )
    tabla = pd.DataFrame(filas)
    punto_quiebre = (
        riesgo_referencia / bruto_objetivo if bruto_objetivo > 0 else np.nan
    )
    return {
        "tabla": tabla,
        "punto_quiebre": float(punto_quiebre),
        "canal_objetivo": canal_objetivo,
        "canal_referencia": canal_referencia,
        "tasa_base_objetivo": float(objetivo["tasa_exito_base_SIM"]),
        "riesgo_referencia": float(riesgo_referencia),
        "bruto_objetivo": float(bruto_objetivo),
    }


def sensibilidad_sobrecosto(
    portafolio: pd.DataFrame,
    presupuesto_total: float = PRESUPUESTO_TOTAL,
    promo: float | None = None,
    factores: Iterable[float] = (1.00, 1.01, 1.015, 1.02, 1.05, 1.10, 1.15),
) -> pd.DataFrame:
    """Qué pasa si el costo máximo se sobrepasa en cierto porcentaje."""
    if promo is None:
        promo = float(
            cargar_canales()
            .set_index("canal_simulado")
            .loc[CANAL_BASE, "inversion_promocion_usd_SIM"]
        )
    base = float(portafolio["costo_max"].sum())
    filas = []
    for factor in factores:
        total = base * factor + promo
        filas.append(
            {
                "factor_sobrecosto": factor,
                "sobrecosto_pct": (factor - 1) * 100,
                "costo_produccion_ajustado": base * factor,
                "costo_total_ajustado": total,
                "presupuesto_total": presupuesto_total,
                "holgura": presupuesto_total - total,
                "dentro_presupuesto": total <= presupuesto_total,
            }
        )
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Resultados completos y exportación
# ---------------------------------------------------------------------------
def calcular_resultados(
    candidatos: pd.DataFrame | None = None,
    canales: pd.DataFrame | None = None,
    presupuesto_total: float = PRESUPUESTO_TOTAL,
    pesos: tuple[float, float, float] = PESOS_BASE,
) -> dict:
    """Ejecuta el flujo completo y devuelve todos los objetos para los entregables."""
    if candidatos is None:
        candidatos = cargar_candidatos()
    if canales is None:
        canales = cargar_canales()

    canal_base = canales.set_index("canal_simulado").loc[CANAL_BASE]
    promo_base = float(canal_base["inversion_promocion_usd_SIM"])
    produccion_base = presupuesto_total - promo_base

    cortos = candidatos[candidatos["es_corto"]].copy()
    base = seleccionar(
        cortos,
        presupuesto_produccion=produccion_base,
        pesos=pesos,
        costo_col="costo_max",
    )

    if not base["factible"]:
        raise RuntimeError(f"El portafolio base no es factible: {base['estado']}")

    seleccion_base = base["seleccion"]
    evaluacion_base = evaluar_portafolio(seleccion_base, canal=canal_base)

    canales_reoptimizados = escenarios_canal(
        cortos,
        canales=canales,
        presupuesto_total=presupuesto_total,
        pesos=pesos,
        optimizar=True,
    )
    canales_fijos = canales_portafolio_fijo(seleccion_base, canales=canales)

    anclas = escenarios_ancla(
        candidatos=candidatos,
        presupuesto_produccion=produccion_base,
        pesos=pesos,
    )

    evaluacion_ancla_confiable = (
        evaluar_portafolio(anclas["ancla_confiable"]["seleccion"], canal=canal_base)
        if anclas["ancla_confiable"]["factible"]
        else {"factible": False}
    )
    evaluacion_ancla_cualquiera = (
        evaluar_portafolio(anclas["ancla_cualquiera"]["seleccion"], canal=canal_base)
        if anclas["ancla_cualquiera"]["factible"]
        else {"factible": False}
    )

    comparacion_estrategias = pd.DataFrame(
        [
            {
                "estrategia": "15 cortos nuevos",
                "factible": True,
                "tipo": "Base",
                **evaluacion_base,
            },
            {
                "estrategia": "1 ancla confiable + 14 cortos",
                "factible": bool(anclas["ancla_confiable"]["factible"]),
                "tipo": "Alternativa",
                "motivo": anclas["ancla_confiable"]["estado"],
                **evaluacion_ancla_confiable,
            },
            {
                "estrategia": "1 ancla con pocos votos + 14 cortos",
                "factible": bool(anclas["ancla_cualquiera"]["factible"]),
                "tipo": "Alternativa riesgosa",
                "motivo": anclas["ancla_cualquiera"]["estado"],
                **evaluacion_ancla_cualquiera,
            },
        ]
    )

    sens_presupuesto = sensibilidad_presupuesto(
        cortos,
        canal=canal_base,
        presupuestos_totales=(3_000_000, 3_500_000, 4_000_000, 4_500_000, 5_000_000),
        pesos=pesos,
    )
    sens_pesos = sensibilidad_pesos(
        cortos,
        presupuesto_produccion=produccion_base,
        seleccion_base=seleccion_base,
        costo_col="costo_max",
        canal=canal_base,
    )
    sens_cuotas = sensibilidad_sin_cuotas(
        cortos,
        presupuesto_produccion=produccion_base,
        seleccion_base=seleccion_base,
        pesos=pesos,
        canal=canal_base,
    )
    sens_tasa = sensibilidad_tasa_exito(seleccion_base, canales=canales)
    sens_costo = sensibilidad_sobrecosto(
        seleccion_base, presupuesto_total=presupuesto_total, promo=promo_base
    )

    return {
        "candidatos": candidatos,
        "canales": canales,
        "canal_base": canal_base,
        "presupuesto_total": presupuesto_total,
        "presupuesto_produccion": produccion_base,
        "pesos": pesos,
        "base_resultado": base,
        "seleccion_base": seleccion_base,
        "evaluacion_base": evaluacion_base,
        "canales_reoptimizados": canales_reoptimizados,
        "canales_fijos": canales_fijos,
        "anclas": anclas,
        "comparacion_estrategias": comparacion_estrategias,
        "sensibilidad_presupuesto": sens_presupuesto,
        "sensibilidad_pesos": sens_pesos,
        "sensibilidad_cuotas": sens_cuotas,
        "sensibilidad_tasa_exito": sens_tasa,
        "sensibilidad_sobrecosto": sens_costo,
        "tabla_base": tabla_portafolio(seleccion_base),
    }


def _json_default(obj):
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (pd.Timestamp,)):
        return obj.isoformat()
    raise TypeError(f"No serializable: {type(obj)}")


def exportar_resultados(resultados: dict, destino: Path | None = None) -> dict[str, Path]:
    """Guarda las tablas principales en data/processed y un resumen JSON."""
    destino = Path(destino or PROCESSED_DIR)
    destino.mkdir(parents=True, exist_ok=True)
    rutas: dict[str, Path] = {}

    tablas = {
        "portafolio_base": resultados["tabla_base"],
        "escenarios_canal_reoptimizado": resultados["canales_reoptimizados"],
        "escenarios_canal_fijo": resultados["canales_fijos"],
        "comparacion_estrategias": resultados["comparacion_estrategias"],
        "sensibilidad_presupuesto": resultados["sensibilidad_presupuesto"],
        "sensibilidad_pesos": resultados["sensibilidad_pesos"],
        "sensibilidad_tasa_exito": resultados["sensibilidad_tasa_exito"]["tabla"],
        "sensibilidad_sobrecosto": resultados["sensibilidad_sobrecosto"],
    }

    # Portafolio sin cuotas para el anexo de diversidad
    if resultados["sensibilidad_cuotas"]["factible_sin_cuotas"]:
        tablas["portafolio_sin_cuotas"] = tabla_portafolio(
            resultados["sensibilidad_cuotas"]["sin_cuotas"]["seleccion"]
        )

    # Escenario de ancla factible (si existe)
    if resultados["anclas"]["ancla_cualquiera"]["factible"]:
        tablas["portafolio_ancla_cualquiera"] = tabla_portafolio(
            resultados["anclas"]["ancla_cualquiera"]["seleccion"]
        )

    for nombre, df in tablas.items():
        ruta = destino / f"{nombre}.csv"
        df.to_csv(ruta, index=False, encoding="utf-8-sig")
        rutas[nombre] = ruta

    resumen = {
        "presupuesto_total": resultados["presupuesto_total"],
        "presupuesto_produccion": resultados["presupuesto_produccion"],
        "pesos": resultados["pesos"],
        "canal_base": CANAL_BASE,
        "evaluacion_base": resultados["evaluacion_base"],
        "punto_quiebre_tasa_exito": resultados["sensibilidad_tasa_exito"]["punto_quiebre"],
        "canal_referencia": resultados["sensibilidad_tasa_exito"]["canal_referencia"],
        "ancla_confiable_factible": resultados["anclas"]["ancla_confiable"]["factible"],
        "ancla_cualquiera_factible": resultados["anclas"]["ancla_cualquiera"]["factible"],
        "anclas_confiables_disponibles": resultados["anclas"]["anclas_confiables_disponibles"],
    }
    ruta_json = destino / "resumen_ejecutivo.json"
    ruta_json.write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2, default=_json_default),
        encoding="utf-8",
    )
    rutas["resumen_ejecutivo"] = ruta_json

    return rutas


if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    resultados = calcular_resultados()
    rutas = exportar_resultados(resultados)
    print("=== PORTAFOLIO BASE ===")
    print(resultados["tabla_base"].to_string(index=False))
    print("\n=== EVALUACIÓN BASE ===")
    for clave, valor in resultados["evaluacion_base"].items():
        if isinstance(valor, float):
            print(f"{clave:34s} {valor:,.2f}")
        else:
            print(f"{clave:34s} {valor}")
    print("\n=== CANALES (portafolio fijo) ===")
    print(
        resultados["canales_fijos"][
            [
                "canal",
                "promocion",
                "tasa_exito",
                "multiplicador",
                "alcance_bruto",
                "alcance_ajustado_riesgo",
                "costo_total_max",
            ]
        ].to_string(index=False)
    )
    print("\n=== ANCLA ===")
    print(resultados["comparacion_estrategias"][
        ["estrategia", "factible", "n_titulos", "audiencia_base", "alcance_ajustado_riesgo", "costo_total_max"]
    ].to_string(index=False))
    print("\n=== PUNTO DE QUIEBRE TASA DE ÉXITO ===")
    print(resultados["sensibilidad_tasa_exito"]["punto_quiebre"])
    print("\nArchivos exportados:")
    for nombre, ruta in rutas.items():
        print(f"- {nombre}: {ruta}")
