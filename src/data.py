"""
Carga, limpieza e integración del Dataset Audiovisual 2.0 para el caso G03.

Este módulo es la única fuente de verdad para el notebook y el dashboard.
Todas las rutas son relativas a la raíz del proyecto.

Reglas de interpretación (guía EFT):
- El catálogo NO es "el catálogo de Netflix"; es una muestra depurada de 32.471 filas.
- Los 480 cortos son proyectos ficticios: no son estrenos reales.
- Los 400 títulos de "Animación catálogo" son títulos existentes con un costo de
  adaptación/reedición HIPOTÉTICO, no un presupuesto histórico.
- Presupuesto/recaudación faltantes no equivalen a cero.
- Popularidad de la fuente no son visualizaciones.
- Idioma original no implica doblaje disponible.
- País de producción no implica derechos territoriales.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
IMAGES_DIR = BASE_DIR / "images"

# ---------------------------------------------------------------------------
# Traducciones para mostrar en español
# ---------------------------------------------------------------------------
PAIS_ES = {
    "United States of America": "Estados Unidos",
    "Japan": "Japón",
    "China": "China",
    "South Korea": "Corea del Sur",
    "United Kingdom": "Reino Unido",
    "France": "Francia",
    "Canada": "Canadá",
    "India": "India",
    "Germany": "Alemania",
    "Belgium": "Bélgica",
    "Spain": "España",
    "Australia": "Australia",
    "Mexico": "México",
    "Philippines": "Filipinas",
    "Brazil": "Brasil",
    "Argentina": "Argentina",
    "Chile": "Chile",
    "Colombia": "Colombia",
    "Peru": "Perú",
    "South Africa": "Sudáfrica",
    "Nigeria": "Nigeria",
    "Portugal": "Portugal",
    "Italy": "Italia",
    "Poland": "Polonia",
    "Turkey": "Turquía",
    "Russia": "Rusia",
    "Netherlands": "Países Bajos",
    "Sweden": "Suecia",
    "Norway": "Noruega",
    "Denmark": "Dinamarca",
    "Finland": "Finlandia",
    "Ireland": "Irlanda",
    "New Zealand": "Nueva Zelanda",
    "Thailand": "Tailandia",
    "Indonesia": "Indonesia",
    "Malaysia": "Malasia",
    "Singapore": "Singapur",
    "Israel": "Israel",
    "Egypt": "Egipto",
    "Morocco": "Marruecos",
    "Kenya": "Kenia",
    "Ghana": "Ghana",
    "Ukraine": "Ucrania",
    "Czech Republic": "República Checa",
    "Austria": "Austria",
    "Switzerland": "Suiza",
    "Greece": "Grecia",
    "Hungary": "Hungría",
    "Romania": "Rumania",
    "Iceland": "Islandia",
    "Luxembourg": "Luxemburgo",
    "Croatia": "Croacia",
    "Serbia": "Serbia",
    "Bulgaria": "Bulgaria",
    "Estonia": "Estonia",
    "Latvia": "Letonia",
    "Lithuania": "Lituania",
    "Slovenia": "Eslovenia",
    "Slovakia": "Eslovaquia",
    "Pakistan": "Pakistán",
    "Bangladesh": "Bangladesh",
    "Vietnam": "Vietnam",
    "Taiwan": "Taiwán",
    "Hong Kong": "Hong Kong",
    "Saudi Arabia": "Arabia Saudita",
    "United Arab Emirates": "Emiratos Árabes Unidos",
    "Qatar": "Catar",
    "Iran": "Irán",
    "Iraq": "Irak",
    "Lebanon": "Líbano",
    "Jordan": "Jordania",
    "Kuwait": "Kuwait",
    "Algeria": "Argelia",
    "Tunisia": "Túnez",
    "Senegal": "Senegal",
    "Cameroon": "Camerún",
    "Ivory Coast": "Costa de Marfil",
    "Burkina Faso": "Burkina Faso",
    "Ethiopia": "Etiopía",
    "Tanzania": "Tanzania",
    "Uganda": "Uganda",
    "Zimbabwe": "Zimbabue",
    "Mozambique": "Mozambique",
    "Angola": "Angola",
    "Cuba": "Cuba",
    "Puerto Rico": "Puerto Rico",
    "Dominican Republic": "República Dominicana",
    "Guatemala": "Guatemala",
    "Costa Rica": "Costa Rica",
    "Panama": "Panamá",
    "Uruguay": "Uruguay",
    "Paraguay": "Paraguay",
    "Bolivia": "Bolivia",
    "Ecuador": "Ecuador",
    "Venezuela": "Venezuela",
    "Honduras": "Honduras",
    "El Salvador": "El Salvador",
    "Nicaragua": "Nicaragua",
}

IDIOMA_ES = {
    "en": "Inglés",
    "es": "Español",
    "pt": "Portugués",
    "ja": "Japonés",
    "fr": "Francés",
    "hi": "Hindi",
    "ko": "Coreano",
    "tl": "Tagalo",
    "de": "Alemán",
    "zh": "Chino",
    "cn": "Cantonés",
    "it": "Italiano",
    "ar": "Árabe",
    "ru": "Ruso",
    "tr": "Turco",
    "nl": "Neerlandés",
    "th": "Tailandés",
    "pl": "Polaco",
    "sv": "Sueco",
    "no": "Noruego",
    "da": "Danés",
    "fi": "Finlandés",
    "id": "Indonesio",
    "ms": "Malayo",
    "vi": "Vietnamita",
    "he": "Hebreo",
    "el": "Griego",
    "uk": "Ucraniano",
    "cs": "Checo",
    "hu": "Húngaro",
    "ro": "Rumano",
    "fa": "Persa",
    "bn": "Bengalí",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
    "xx": "Sin dato",
}

GENERO_ES = {
    "Action": "Acción",
    "Adventure": "Aventura",
    "Animation": "Animación",
    "Comedy": "Comedia",
    "Crime": "Crimen",
    "Documentary": "Documental",
    "Drama": "Drama",
    "Family": "Familia",
    "Fantasy": "Fantasía",
    "History": "Historia",
    "Horror": "Terror",
    "Music": "Música",
    "Mystery": "Misterio",
    "Romance": "Romance",
    "Science Fiction": "Ciencia ficción",
    "TV Movie": "Película de TV",
    "Thriller": "Suspenso",
    "War": "Bélico",
    "Western": "Western",
    "Kids": "Infantil",
    "Reality": "Reality",
    "Talk": "Conversación",
    "Soap": "Teleserie",
    "News": "Noticias",
    "Action & Adventure": "Acción y aventura",
    "Sci-Fi & Fantasy": "Ciencia ficción y fantasía",
    "War & Politics": "Guerra y política",
    "Unknown": "Sin clasificar",
}

REGION_ES = {
    "América Latina": "América Latina",
    "Asia-Pacífico": "Asia-Pacífico",
    "Europa": "Europa",
    "Norteamérica": "Norteamérica",
    "Medio Oriente y África": "Medio Oriente y África",
    "Europa/Asia": "Europa/Asia",
    "Otros / por revisar": "Otros / por revisar",
}

ORDEN_REGIONES = [
    "América Latina",
    "Asia-Pacífico",
    "Europa",
    "Norteamérica",
    "Medio Oriente y África",
    "Europa/Asia",
    "Otros / por revisar",
]


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
def _leer(nombre: str, **kwargs) -> pd.DataFrame:
    ruta = DATA_DIR / nombre
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró {ruta}")
    return pd.read_csv(ruta, encoding="utf-8-sig", **kwargs)


def cargar_datos() -> dict[str, pd.DataFrame]:
    """Carga todos los archivos del proyecto G03."""
    return {
        "catalogo": _leer("catalogo_audiovisual_2_0.csv"),
        "genero": _leer("contenido_genero.csv"),
        "pais": _leer("contenido_pais.csv"),
        "idioma": _leer("contenido_idioma.csv"),
        "proyectos": _leer("proyectos_animacion_cortos.csv"),
        "canales": _leer("canales_distribucion_escenario.csv"),
        "costos_series": _leer("costos_series_estimados_SIM.csv"),
        "dim_paises": _leer("dim_paises.csv"),
        "dim_idiomas": _leer("dim_idiomas.csv"),
        "diccionario": _leer("DICCIONARIO_CAMPOS.csv"),
    }


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def _minmax(serie: pd.Series) -> pd.Series:
    """Normaliza a 0-100. Si la serie es constante, devuelve 0."""
    s = serie.astype(float)
    rango = s.max() - s.min()
    if not np.isfinite(rango) or rango == 0:
        return pd.Series(50.0, index=serie.index)
    return (s - s.min()) / rango * 100


def _primer_genero(texto: object) -> str:
    if pd.isna(texto):
        return "Sin clasificar"
    return str(texto).split(",")[0].strip()


def _lista_generos(texto: object) -> list[str]:
    if pd.isna(texto):
        return ["Sin clasificar"]
    return [g.strip() for g in str(texto).split(",") if g.strip()]


def _traducir_genero(g: str) -> str:
    return GENERO_ES.get(g, g)


def _traducir_pais(p: object) -> str:
    if pd.isna(p):
        return "Sin dato"
    return PAIS_ES.get(str(p), str(p))


def _traducir_idioma(codigo: object) -> str:
    if pd.isna(codigo):
        return "Sin dato"
    return IDIOMA_ES.get(str(codigo), str(codigo).upper())


def _normalizar_region(region: object) -> str:
    if pd.isna(region):
        return "Otros / por revisar"
    return REGION_ES.get(str(region), str(region))


# ---------------------------------------------------------------------------
# Candidatos G03: 480 cortos + 400 títulos del catálogo
# ---------------------------------------------------------------------------
def construir_candidatos(datos: dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    """
    Integra el archivo de proyectos G03 con el catálogo y las dimensiones.

    Devuelve una fila por contenido_id (880), con:
    - metadatos legibles (título, técnica, género, país, región, idioma);
    - costos central/min/max;
    - métricas simuladas de audiencia, valor cultural y viabilidad;
    - puntajes normalizados y el índice de prioridad base.
    """
    if datos is None:
        datos = cargar_datos()

    proyectos = datos["proyectos"].copy()
    catalogo = datos["catalogo"].copy()
    dim_paises = datos["dim_paises"].copy()

    # El catálogo tiene 29 columnas; solo necesitamos las que se usan.
    columnas_catalogo = [
        "contenido_id",
        "titulo",
        "tipo_origen",
        "formato",
        "tecnica_produccion",
        "es_animacion_fuente",
        "anio_estreno",
        "idioma_original_fuente",
        "pais_principal_referencia",
        "generos_fuente_texto",
        "minutos_duracion",
        "voto_promedio_fuente",
        "votos_numero_fuente",
        "popularidad_indice_fuente",
        "presupuesto_usd_fuente",
        "recaudacion_usd_fuente",
        "origen_registro",
    ]
    catalogo = catalogo[columnas_catalogo]

    c = proyectos.merge(catalogo, on="contenido_id", how="left", validate="one_to_one")

    # Tipo de candidato y técnica
    c["tipo_candidato"] = np.where(
        c["linea"].eq("Animación catálogo"), "Título del catálogo", "Corto nuevo"
    )
    c["es_animacion"] = np.where(
        c["linea"].isin(["Corto animado", "Animación catálogo"]), 1, 0
    )
    c["tecnica"] = np.where(c["es_animacion"].eq(1), "Animación", "Acción real")

    # Género, país, región e idioma legibles
    c["genero_original"] = c["generos_fuente_texto"].apply(_primer_genero)
    c["genero"] = c["genero_original"].map(_traducir_genero)
    c["generos_lista"] = c["generos_fuente_texto"].apply(
        lambda x: [_traducir_genero(g) for g in _lista_generos(x)]
    )
    c["pais_original"] = c["pais_principal_referencia"].fillna("Sin dato")
    c["pais"] = c["pais_original"].map(_traducir_pais)
    c["idioma_codigo"] = c["idioma_original_fuente"].fillna("Sin dato")
    c["idioma"] = c["idioma_codigo"].map(_traducir_idioma)

    # Región analítica desde dim_paises (por país de producción principal)
    region_map = (
        dim_paises.drop_duplicates("pais_produccion")
        .set_index("pais_produccion")["region_analitica"]
        .to_dict()
    )
    c["region"] = (
        c["pais_original"].map(region_map).map(_normalizar_region).fillna("Otros / por revisar")
    )

    # Costos y métricas simuladas
    c = c.rename(
        columns={
            "costo_desarrollo_SIM_usd": "costo_central",
            "costo_min_SIM_usd": "costo_min",
            "costo_max_SIM_usd": "costo_max",
            "audiencia_proyectada_12m_SIM": "audiencia",
            "indice_valor_cultural_SIM": "valor_cultural",
            "indice_viabilidad_SIM": "viabilidad",
        }
    )
    c["minutos"] = c["minutos_PLAN"]
    c["es_corto"] = c["tipo_candidato"].eq("Corto nuevo")
    c["es_ancla"] = c["tipo_candidato"].eq("Título del catálogo")

    # Etiqueta legible para tablas y gráficos
    c["etiqueta"] = (
        c["titulo"].fillna(c["contenido_id"])
        + " · "
        + c["pais"]
        + " · "
        + c["genero"]
    )

    # Puntajes normalizados sobre los 880 candidatos para que sean comparables
    c["score_audiencia"] = _minmax(c["audiencia"])
    c["score_cultural"] = _minmax(c["valor_cultural"])
    c["score_viabilidad"] = _minmax(c["viabilidad"])

    # Índice de prioridad base: 45% audiencia, 30% cultura, 25% viabilidad
    c["score_base"] = (
        0.45 * c["score_audiencia"]
        + 0.30 * c["score_cultural"]
        + 0.25 * c["score_viabilidad"]
    )

    # Eficiencia: audiencia proyectada por millón de dólares
    c["audiencia_por_millon"] = np.where(
        c["costo_central"] > 0, c["audiencia"] / (c["costo_central"] / 1_000_000), np.nan
    )

    # Columnas ordenadas
    orden = [
        "contenido_id",
        "titulo",
        "etiqueta",
        "tipo_candidato",
        "linea",
        "tecnica",
        "es_animacion",
        "genero",
        "generos_lista",
        "pais",
        "region",
        "idioma",
        "minutos",
        "anio_estreno",
        "costo_central",
        "costo_min",
        "costo_max",
        "audiencia",
        "valor_cultural",
        "viabilidad",
        "score_audiencia",
        "score_cultural",
        "score_viabilidad",
        "score_base",
        "audiencia_por_millon",
        "voto_promedio_fuente",
        "votos_numero_fuente",
        "popularidad_indice_fuente",
        "formato",
        "tipo_origen",
        "origen_registro",
        "es_corto",
        "es_ancla",
        "naturaleza",
    ]
    return c[orden].sort_values(["tipo_candidato", "score_base"], ascending=[True, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Contexto del catálogo original (sin proyectos ficticios)
# ---------------------------------------------------------------------------
def construir_contexto_catalogo(datos: dict[str, pd.DataFrame] | None = None) -> dict[str, pd.DataFrame]:
    """
    Analiza el catálogo original (31.991 filas) para justificar la estrategia.

    Importante: excluye los 480 cortos ficticios. El catálogo es una muestra
    de 1.000 títulos por año y tipo, no la producción mundial absoluta.
    """
    if datos is None:
        datos = cargar_datos()

    cat = datos["catalogo"].copy()
    gen = datos["genero"].copy()
    pai = datos["pais"].copy()
    dim_p = datos["dim_paises"].copy()

    # Solo títulos originales (no proyectos ficticios)
    real = cat[cat["origen_registro"].eq("archivo_original_no_verificado")].copy()
    real["es_animacion"] = real["es_animacion_fuente"].eq(1)
    real["region"] = (
        real["pais_principal_referencia"]
        .map(dim_p.drop_duplicates("pais_produccion").set_index("pais_produccion")["region_analitica"])
        .map(_normalizar_region)
        .fillna("Otros / por revisar")
    )
    real["pais_es"] = real["pais_principal_referencia"].map(_traducir_pais)
    real["idioma"] = real["idioma_original_fuente"].map(_traducir_idioma)

    # Universo de rating confiable: al menos 50 votos y rating > 0
    confiable = real[
        real["votos_numero_fuente"].ge(50)
        & real["voto_promedio_fuente"].gt(0)
        & real["voto_promedio_fuente"].notna()
    ].copy()

    # Comparación animación vs no animación.
    # Solo títulos con rating informado (> 0): un 0 no es una calificación,
    # es ausencia de evidencia y no debe entrar en la mediana.
    con_rating = real[
        real["voto_promedio_fuente"].gt(0)
        & real["voto_promedio_fuente"].notna()
    ].copy()
    comparacion = (
        con_rating.groupby("es_animacion")
        .agg(
            titulos=("contenido_id", "size"),
            rating_mediana=("voto_promedio_fuente", "median"),
            votos_mediana=("votos_numero_fuente", "median"),
            popularidad_mediana=("popularidad_indice_fuente", "median"),
        )
        .reset_index()
    )
    comparacion["tipo"] = np.where(comparacion["es_animacion"], "Animación", "No animación")

    comparacion_confiable = (
        confiable.groupby("es_animacion")
        .agg(
            titulos=("contenido_id", "size"),
            rating_mediana=("voto_promedio_fuente", "median"),
            rating_promedio=("voto_promedio_fuente", "mean"),
            votos_mediana=("votos_numero_fuente", "median"),
            pct_bien_evaluados=("voto_promedio_fuente", lambda s: (s >= 7).mean() * 100),
        )
        .reset_index()
    )
    comparacion_confiable["tipo"] = np.where(
        comparacion_confiable["es_animacion"], "Animación", "No animación"
    )

    # Animación por región (solo títulos originales)
    anim = real[real["es_animacion"]].copy()
    por_region = (
        anim.groupby("region")
        .agg(
            titulos=("contenido_id", "size"),
            rating_mediana=("voto_promedio_fuente", "median"),
            votos_mediana=("votos_numero_fuente", "median"),
        )
        .reset_index()
        .sort_values("titulos", ascending=False)
    )
    por_region["participacion"] = por_region["titulos"] / por_region["titulos"].sum() * 100

    # Animación por país (top 12)
    por_pais = (
        anim.groupby("pais_es")
        .agg(
            titulos=("contenido_id", "size"),
            rating_mediana=("voto_promedio_fuente", "median"),
            votos_mediana=("votos_numero_fuente", "median"),
        )
        .reset_index()
        .sort_values("titulos", ascending=False)
    )
    por_pais["participacion"] = por_pais["titulos"] / por_pais["titulos"].sum() * 100

    # Géneros de animación usando la tabla puente (multigénero)
    gen_anim = gen.merge(
        anim[["contenido_id", "es_animacion"]], on="contenido_id", how="inner"
    )
    generos = (
        gen_anim.groupby("genero")
        .agg(titulos=("contenido_id", "nunique"))
        .reset_index()
        .sort_values("titulos", ascending=False)
    )
    generos["genero_es"] = generos["genero"].map(_traducir_genero)
    generos["participacion"] = generos["titulos"] / generos["titulos"].sum() * 100

    # Géneros con rating mediano (unir rating del catálogo)
    rating_por_genero = (
        gen_anim.merge(
            confiable[["contenido_id", "voto_promedio_fuente", "votos_numero_fuente"]],
            on="contenido_id",
            how="inner",
        )
        .groupby("genero")
        .agg(
            titulos=("contenido_id", "nunique"),
            rating_mediana=("voto_promedio_fuente", "median"),
            votos_mediana=("votos_numero_fuente", "median"),
        )
        .reset_index()
        .sort_values("titulos", ascending=False)
    )
    rating_por_genero["genero_es"] = rating_por_genero["genero"].map(_traducir_genero)

    # Idiomas de animación
    idiomas = (
        anim.groupby("idioma")
        .agg(titulos=("contenido_id", "size"))
        .reset_index()
        .sort_values("titulos", ascending=False)
    )
    idiomas["participacion"] = idiomas["titulos"] / idiomas["titulos"].sum() * 100

    # Cobertura de tablas puente (para declarar limitaciones)
    cobertura = pd.DataFrame(
        {
            "tabla": ["contenido_genero", "contenido_pais", "contenido_idioma"],
            "contenidos_cubiertos": [gen["contenido_id"].nunique(), pai["contenido_id"].nunique(), datos["idioma"]["contenido_id"].nunique()],
            "total_catalogo": [len(cat), len(cat), len(cat)],
        }
    )
    cobertura["cobertura_pct"] = cobertura["contenidos_cubiertos"] / cobertura["total_catalogo"] * 100

    return {
        "real": real,
        "confiable": confiable,
        "comparacion": comparacion,
        "comparacion_confiable": comparacion_confiable,
        "animacion": anim,
        "por_region": por_region,
        "por_pais": por_pais,
        "generos": generos,
        "rating_por_genero": rating_por_genero,
        "idiomas": idiomas,
        "cobertura": cobertura,
    }


# ---------------------------------------------------------------------------
# Calidad de datos: tabla de hallazgos
# ---------------------------------------------------------------------------
def tabla_calidad(datos: dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    """Resume los principales hallazgos de calidad y su tratamiento."""
    if datos is None:
        datos = cargar_datos()
    cat = datos["catalogo"]
    pro = datos["proyectos"]
    gen = datos["genero"]
    pai = datos["pais"]
    idi = datos["idioma"]
    cortos = cat[cat["formato"].eq("Cortometraje")]
    anclas = pro[pro["linea"].eq("Animación catálogo")]

    filas = [
        (
            "Catálogo total",
            f"{len(cat):,} filas; {cat['contenido_id'].nunique():,} IDs únicos",
            "Clave única contenido_id. No hay duplicados por ID.",
            "Se usa contenido_id como llave primaria.",
        ),
        (
            "Original vs ficticio",
            f"{cat['origen_registro'].eq('archivo_original_no_verificado').sum():,} originales + "
            f"{cat['origen_registro'].ne('archivo_original_no_verificado').sum():,} ficticios",
            "Los 480 cortos son proyectos inventados; no son estrenos reales.",
            "Se separan: el contexto histórico usa solo originales.",
        ),
        (
            "Proyectos G03",
            f"{len(pro):,} filas = {pro['linea'].ne('Animación catálogo').sum():,} cortos + "
            f"{len(anclas):,} títulos del catálogo",
            "No son 880 candidatos nuevos: 400 ya existen en el catálogo.",
            "Se separan las líneas y se comparan como estrategias distintas.",
        ),
        (
            "Costo de adaptación",
            f"Anclas: US${anclas['costo_desarrollo_SIM_usd'].min():,.0f} a "
            f"US${anclas['costo_desarrollo_SIM_usd'].max():,.0f}",
            "Son costos hipotéticos de adaptación/reedición, no presupuestos históricos.",
            "No se suman al catálogo ni se comparan con taquilla.",
        ),
        (
            "Años de los cortos",
            "30 cortos por año, 2010-2025",
            "Distribución artificial; no es una tendencia real de estrenos.",
            "No se usa el año para inferir demanda ni evolución histórica.",
        ),
        (
            "Ratings y votos",
            f"{cat['voto_promedio_fuente'].isna().sum():,} ratings nulos; "
            f"{(cat['votos_numero_fuente'] == 0).sum():,} títulos con 0 votos",
            "Rating 0 o pocos votos no es calidad; es falta de evidencia.",
            "Para contexto se exige ≥50 votos y rating > 0.",
        ),
        (
            "Presupuesto y recaudación",
            f"{cat['presupuesto_usd_fuente'].isna().sum():,} presupuestos nulos; "
            f"{cat['recaudacion_usd_fuente'].isna().sum():,} recaudaciones nulas",
            "Faltante no significa cero dólares.",
            "No se rellenan con cero; se excluyen de cálculos financieros.",
        ),
        (
            "Tablas puente",
            f"Género cubre {gen['contenido_id'].nunique():,}; país cubre {pai['contenido_id'].nunique():,}; "
            f"idioma cubre {idi['contenido_id'].nunique():,} de {len(cat):,}",
            "Género y país no cubren el 100%; un título puede tener varios géneros/países.",
            "Para conteos se usa nunique; se declara la cobertura.",
        ),
        (
            "Métricas de decisión",
            "Audiencia, viabilidad y valor cultural son SIM",
            "No son observaciones históricas ni promesas de desempeño.",
            "Toda la recomendación se etiqueta como ejercicio simulado.",
        ),
        (
            "Canales de promoción",
            f"{len(datos['canales']):,} escenarios inventados",
            "Tasas de éxito y multiplicadores no provienen de campañas reales.",
            "Se usan para comparar supuestos, no como hechos.",
        ),
    ]
    return pd.DataFrame(filas, columns=["tema", "hallazgo", "implicancia", "tratamiento"])


# ---------------------------------------------------------------------------
# Exportación
# ---------------------------------------------------------------------------
def guardar_procesados(candidatos: pd.DataFrame, contexto: dict[str, pd.DataFrame]) -> None:
    """Guarda tablas procesadas para el dashboard y la reproducibilidad.

    No se guardan las tablas grandes (`real`, `confiable`, `animacion`) porque
    son derivables del catálogo original y solo inflan el repositorio.
    """
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    candidatos.to_csv(PROCESSED_DIR / "candidatos.csv", index=False, encoding="utf-8-sig")
    excluir = {"real", "confiable", "animacion"}
    for nombre, df in contexto.items():
        if isinstance(df, pd.DataFrame) and nombre not in excluir:
            df.to_csv(PROCESSED_DIR / f"contexto_{nombre}.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    datos = cargar_datos()
    candidatos = construir_candidatos(datos)
    contexto = construir_contexto_catalogo(datos)
    guardar_procesados(candidatos, contexto)
    print(f"Candidatos: {len(candidatos):,} filas")
    print(candidatos["tipo_candidato"].value_counts().to_string())
    print(f"Contexto: {len(contexto['real']):,} títulos originales")
    print(tabla_calidad(datos).to_string(index=False))
