"""
Construye la presentación ejecutiva G03 (8 diapositivas) con python-pptx.

Uso:
    python -m src.build_presentation

Toma los números de src/portfolio.py para no duplicar la fuente de verdad.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

try:
    from . import portfolio as pf
except ImportError:  # pragma: no cover
    import portfolio as pf  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "Presentacion_Ejecutiva_G03.pptx"

# Paleta del informe
NAVY = RGBColor(0x1F, 0x3B, 0x57)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
ORANGE = RGBColor(0xE7, 0x6F, 0x51)
GOLD = RGBColor(0xE9, 0xC4, 0x6A)
LIGHT = RGBColor(0xF3, 0xF7, 0xFA)
BORDER = RGBColor(0xD7, 0xE0, 0xE8)
GRAY = RGBColor(0x64, 0x74, 0x8B)
DARK = RGBColor(0x14, 0x2B, 0x42)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

W, H = Inches(13.333), Inches(7.5)


def num(v: float, d: int = 0) -> str:
    return f"{v:,.{d}f}".replace(",", "~").replace(".", ",").replace("~", ".")


def money(v: float) -> str:
    return f"US$ {num(v)}"


def mill(v: float, d: int = 2) -> str:
    return f"US$ {num(v / 1_000_000, d)} M"


def textbox(slide, x, y, w, h, text="", size=18, bold=False, color=DARK,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "Segoe UI"
    return tb


def bullets(slide, x, y, w, h, items, size=15, color=DARK, spacing=1.12):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.02)
    for i, (head, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        p.line_spacing = spacing
        r1 = p.add_run()
        r1.text = head
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        r1.font.name = "Segoe UI"
        if body:
            r2 = p.add_run()
            r2.text = " " + body
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
            r2.font.name = "Segoe UI"
    return tb


def rect(slide, x, y, w, h, fill, line=None, radius=True):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    if radius:
        try:
            shape.adjustments[0] = 0.08
        except Exception:
            pass
    return shape


def kpi(slide, x, y, w, h, value, label, accent=NAVY, value_size=24):
    rect(slide, x, y, w, h, LIGHT, BORDER)
    textbox(slide, x + Inches(0.16), y + Inches(0.12), w - Inches(0.28), Inches(0.44),
            value, size=value_size, bold=True, color=accent)
    textbox(slide, x + Inches(0.16), y + Inches(0.58), w - Inches(0.28), Inches(0.32),
            label.upper(), size=9.5, bold=True, color=GRAY)


def base_slide(prs, kicker, title, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # barra superior
    rect(slide, 0, 0, W, Inches(0.09), TEAL, radius=False)
    textbox(slide, Inches(0.6), Inches(0.28), Inches(9), Inches(0.28),
            kicker.upper(), size=10.5, bold=True, color=TEAL)
    textbox(slide, Inches(0.6), Inches(0.56), Inches(12.1), Inches(0.74),
            title, size=27, bold=True, color=NAVY)
    # pie
    line = slide.shapes.add_connector(1, Inches(0.6), Inches(7.08), Inches(12.73), Inches(7.08))
    line.line.color.rgb = BORDER
    line.line.width = Pt(0.75)
    textbox(slide, Inches(0.6), Inches(7.14), Inches(9), Inches(0.24),
            "G03 · Animación y cortometrajes · ADY1104 Audiovisual 2.0 · EFT",
            size=8.5, color=GRAY)
    textbox(slide, Inches(11.9), Inches(7.14), Inches(0.83), Inches(0.24),
            f"{number:02d} / 08", size=8.5, color=GRAY, align=PP_ALIGN.RIGHT)
    return slide


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def tabla(slide, headers, rows, x, y, w, h, col_widths=None, font=10.5,
          header_font=10.5, row_h=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), x, y, w, h)
    table = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Emu(int(w * cw / total))
    if row_h:
        for r in range(len(rows) + 1):
            table.rows[r].height = row_h
    for j, head in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = head
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.margin_left = cell.margin_right = Inches(0.05)
        cell.margin_top = cell.margin_bottom = Inches(0.02)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
        for run in p.runs:
            run.font.size = Pt(header_font)
            run.font.bold = True
            run.font.color.rgb = WHITE
            run.font.name = "Segoe UI"
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            cell.margin_left = cell.margin_right = Inches(0.05)
            cell.margin_top = cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            for run in p.runs:
                run.font.size = Pt(font)
                run.font.color.rgb = DARK
                run.font.name = "Segoe UI"
    return table


def imagen(slide, path, x, y, w, h):
    """Inserta una imagen ajustada al recuadro sin deformarla."""
    from PIL import Image

    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    slide.shapes.add_picture(str(path), x + int((w - nw) / 2), y + int((h - nh) / 2), nw, nh)


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
print("Calculando resultados…")
res = pf.calcular_resultados()
ev = res["evaluacion_base"]
cand = res["candidatos"]
sel = res["seleccion_base"]
comp = res["comparacion_estrategias"]
fijos = res["canales_fijos"].set_index("canal")
propia = fijos.loc["Plataforma propia"]
inter = fijos.loc["Distribución internacional"]
stasa = res["sensibilidad_tasa_exito"]
scosto = res["sensibilidad_sobrecosto"]
spesos = res["sensibilidad_pesos"]
anclas = cand[cand["es_ancla"]]
anclas_conf = anclas[anclas["votos_numero_fuente"].fillna(0) >= 50].sort_values("costo_max")
ancla_barata = anclas_conf.iloc[0]
catorce = cand[cand["es_corto"]].nsmallest(14, "costo_max")
suma_min = float(ancla_barata["costo_max"]) + float(catorce["costo_max"].sum())
deficit = suma_min - res["presupuesto_produccion"]
umbral = res["presupuesto_produccion"] - float(catorce["costo_max"].sum())


def corto(t):
    return str(t).split(" - ")[0].strip()


prs = Presentation()
prs.slide_width, prs.slide_height = W, H

# ---------------------------------------------------------------------------
# 1. Portada
# ---------------------------------------------------------------------------
s = prs.slides.add_slide(prs.slide_layouts[6])
rect(s, 0, 0, W, H, NAVY, radius=False)
rect(s, 0, 0, Inches(0.12), H, TEAL, radius=False)
textbox(s, Inches(0.85), Inches(0.9), Inches(8), Inches(0.3),
        "ADY1104 · AUDIOVISUAL 2.0 · EVALUACIÓN FINAL TRANSVERSAL",
        size=11, bold=True, color=GOLD)
textbox(s, Inches(0.85), Inches(1.35), Inches(5), Inches(0.35),
        "CASO G03", size=13, bold=True, color=TEAL)
textbox(s, Inches(0.85), Inches(1.85), Inches(11.4), Inches(1.7),
        "Animación y cortometrajes:\nqué 15 proyectos producir y por qué canal",
        size=38, bold=True, color=WHITE, spacing=1.05)
rect(s, Inches(0.85), Inches(3.75), Inches(1.6), Inches(0.06), GOLD, radius=False)
textbox(s, Inches(0.85), Inches(3.98), Inches(10.4), Inches(0.7),
        "Una decisión bajo presupuesto vinculante, cuotas de diversidad e incertidumbre simulada.",
        size=16, color=RGBColor(0xD7, 0xE0, 0xE8))
# tarjeta de recomendación
rect(s, Inches(0.85), Inches(4.85), Inches(11.6), Inches(1.02), RGBColor(0x2A, 0x4A, 0x67))
textbox(s, Inches(1.05), Inches(4.97), Inches(11.2), Inches(0.28),
        "RECOMENDACIÓN", size=9.5, bold=True, color=GOLD)
textbox(s, Inches(1.05), Inches(5.24), Inches(11.2), Inches(0.55),
        "15 cortos nuevos · 10 animados y 5 de acción real · plataforma propia · "
        f"costo total máximo {mill(ev['costo_total_max'])}",
        size=14, color=WHITE, bold=True)
textbox(s, Inches(0.85), Inches(6.05), Inches(11.6), Inches(0.35),
        f"Audiencia base {num(ev['audiencia_base'])} · alcance ajustado por riesgo "
        f"{num(ev['alcance_ajustado_riesgo'])} · valor cultural {num(ev['valor_cultural_promedio'], 1)}",
        size=11, color=RGBColor(0xD7, 0xE0, 0xE8))
textbox(s, Inches(0.85), Inches(6.72), Inches(11.6), Inches(0.35),
        "Audiencia: Dirección creativa y programación · Javier Cataldo y Martin Papic · Diciembre 2026 · Datos SIM: no son historia ni pronóstico.",
        size=8.5, color=RGBColor(0x94, 0xA3, 0xB8))
add_notes(
    s,
    "Abrir con la decisión, no con la metodología. Somos una unidad de contenidos con US$ 4 millones "
    "para un ciclo de 12 meses. La recomendación es producir 15 cortos nuevos, 10 animados y 5 de acción real, "
    "y distribuirlos por plataforma propia. El costo total máximo es US$ 3,94 millones y deja holgura. "
    "Aclarar de entrada que audiencia, cultura, viabilidad y canales son datos SIM del caso: no son historia ni pronóstico.",
)

# ---------------------------------------------------------------------------
# 2. Problema y decisión
# ---------------------------------------------------------------------------
s = base_slide(prs, "01 · El problema", "Asignar US$ 4 M entre 15 proyectos y un canal", 2)
kpi(s, Inches(0.6), Inches(1.55), Inches(2.9), Inches(1.0), "US$ 4,0 M", "presupuesto total")
kpi(s, Inches(3.65), Inches(1.55), Inches(2.9), Inches(1.0), "15", "títulos exactos", TEAL)
kpi(s, Inches(6.7), Inches(1.55), Inches(2.9), Inches(1.0), "12", "meses de horizonte", ORANGE)
kpi(s, Inches(9.75), Inches(1.55), Inches(2.98), Inches(1.0), "6–10", "títulos animados", GOLD)
textbox(s, Inches(0.6), Inches(2.85), Inches(5.9), Inches(0.4), "La decisión", size=17, bold=True, color=NAVY)
bullets(s, Inches(0.6), Inches(3.25), Inches(5.9), Inches(2.6), [
    ("Audiencia:", "Dirección creativa y programación (aprueba cartera y promoción)."),
    ("Formato × técnica:", "15 cortos (≤40 min): 10 animados + 5 acción real."),
    ("Género y diversidad:", "9 géneros (animación ≠ infantil), 11 países, 7 idiomas, 5 regiones."),
    ("Canal:", "plataforma propia con US$ 550.000 de promoción."),
], size=13)
textbox(s, Inches(6.85), Inches(2.85), Inches(5.9), Inches(0.4), "Restricciones que aprietan", size=17, bold=True, color=NAVY)
bullets(s, Inches(6.85), Inches(3.25), Inches(5.9), Inches(2.7), [
    ("Presupuesto duro:", "se costea con costo máximo, no con el central."),
    ("Cuotas:", "máx. 2 por género, 2 por país, 4 por idioma y 4 por región."),
    ("Política editorial:", "6 a 10 animados (decisión del equipo; evita monopolio)."),
    ("Incertidumbre:", "presupuesto, pesos, cuotas, éxito y sobrecosto."),
], size=13)
rect(s, Inches(0.6), Inches(6.15), Inches(12.15), Inches(0.62), RGBColor(0xED, 0xF7, 0xF5))
textbox(s, Inches(0.8), Inches(6.25), Inches(11.8), Inches(0.42),
        "El problema no es “qué títulos gustan más”, sino “qué combinación cabe, diversifica y resiste el riesgo”.",
        size=13, bold=True, color=NAVY)
add_notes(
    s,
    "El caso no permite financiar los 880 registros. Hay que elegir 15. La decisión tiene tres partes: qué producir, "
    "cómo diversificar y por qué canal distribuir. El presupuesto es duro, por eso se costea con costo máximo. "
    "Las cuotas limitan concentración: 2 por género principal, 2 por país, 4 por idioma y 4 por región. "
    "La frase que resume el problema es la del recuadro: no es popularidad, es una combinación factible y robusta.",
)

# ---------------------------------------------------------------------------
# 3. Datos
# ---------------------------------------------------------------------------
s = base_slide(prs, "02 · Datos", "880 no son 880 proyectos nuevos", 3)
kpi(s, Inches(0.6), Inches(1.55), Inches(2.9), Inches(1.0), "32.471", "filas del catálogo")
kpi(s, Inches(3.65), Inches(1.55), Inches(2.9), Inches(1.0), "480", "cortos ficticios", TEAL)
kpi(s, Inches(6.7), Inches(1.55), Inches(2.9), Inches(1.0), "400", "títulos ya existentes", ORANGE)
kpi(s, Inches(9.75), Inches(1.55), Inches(2.98), Inches(1.0), "5", "trampas de datos", GOLD)
textbox(s, Inches(0.6), Inches(2.85), Inches(6.0), Inches(0.4), "Las cinco trampas", size=17, bold=True, color=NAVY)
bullets(s, Inches(0.6), Inches(3.25), Inches(6.1), Inches(2.85), [
    ("Duplicación conceptual:", "480 cortos nuevos + 400 títulos que ya existen en el catálogo."),
    ("Años artificiales:", "30 cortos por año entre 2010 y 2025; no hay tendencia real."),
    ("Costos incomparables:", "mediana de corto US$ 195.832 vs catálogo US$ 7,78 M."),
    ("Faltante ≠ cero:", "27.624 presupuestos y 26.826 recaudaciones nulas."),
    ("Métricas SIM:", "audiencia, cultura, viabilidad y canales son escenarios."),
], size=12.5)
textbox(s, Inches(6.95), Inches(2.85), Inches(5.8), Inches(0.4), "Decisión de limpieza", size=17, bold=True, color=NAVY)
rect(s, Inches(6.95), Inches(3.3), Inches(5.8), Inches(2.35), RGBColor(0xFF, 0xF5, 0xEF), RGBColor(0xF0, 0xD4, 0xC8))
textbox(s, Inches(7.15), Inches(3.42), Inches(5.4), Inches(2.15),
        "No se imputan ceros ni se mezclan las dos líneas.\n\n"
        "Animación ≠ público infantil: 62,1% de la animación original no es Kids (14,9%) ni Familia (28,0%).\n\n"
        "Reglas de alcance: no es catálogo de Netflix; 1.000 títulos/año y tipo; idioma ≠ doblaje; popularidad ≠ vistas.",
        size=11.5, color=DARK, spacing=1.08)
textbox(s, Inches(6.95), Inches(5.78), Inches(5.8), Inches(0.65),
        "El catálogo original se usa como contexto; los 400 títulos, solo como estrategia alternativa.",
        size=11.5, color=GRAY)
add_notes(
    s,
    "Este es el hallazgo que más preguntas puede generar. El archivo G03 tiene 880 filas, pero no son 880 proyectos nuevos: "
    "son 480 cortos ficticios más 400 títulos que ya existen en el catálogo común. Si se mezclan, se rompe la comparación de costos. "
    "Además, el brief advierte no equiparar animación con público infantil: en el catálogo original, 62,1% de la animación no es Kids ni Familia. "
    "También aplicamos las reglas de interpretación: no es el catálogo de Netflix, los originales están muestreados a 1.000 por año y tipo, "
    "idioma original no implica doblaje y la popularidad de la fuente no equivale a visualizaciones reales.",
)

# ---------------------------------------------------------------------------
# 4. Método
# ---------------------------------------------------------------------------
s = base_slide(prs, "03 · Método", "Un índice de prioridad y un MILP con restricciones", 4)
textbox(s, Inches(0.6), Inches(1.55), Inches(6.2), Inches(0.4), "Índice de prioridad", size=17, bold=True, color=NAVY)
rect(s, Inches(0.6), Inches(2.0), Inches(6.2), Inches(1.55), LIGHT, BORDER)
textbox(s, Inches(0.8), Inches(2.12), Inches(5.85), Inches(1.3),
        "Sᵢ = 100 × (xᵢ − mín x) / (máx x − mín x)\n\n"
        "Scoreᵢ = 0,45·S(aud) + 0,30·S(cult) + 0,25·S(viab)",
        size=15, color=DARK, spacing=1.15)
kpi(s, Inches(0.6), Inches(3.78), Inches(1.95), Inches(0.95), "45%", "audiencia")
kpi(s, Inches(2.7), Inches(3.78), Inches(1.95), Inches(0.95), "30%", "cultura", TEAL)
kpi(s, Inches(4.8), Inches(3.78), Inches(2.0), Inches(0.95), "25%", "viabilidad", ORANGE)
textbox(s, Inches(0.6), Inches(4.95), Inches(6.2), Inches(1.5),
        "Los puntajes se normalizan sobre los 880 candidatos para que los escenarios sean comparables. "
        "La selección base solo puede elegir cortos nuevos.",
        size=12.5, color=GRAY)
textbox(s, Inches(7.05), Inches(1.55), Inches(5.7), Inches(0.4), "Modelo de selección", size=17, bold=True, color=NAVY)
rect(s, Inches(7.05), Inches(2.0), Inches(5.7), Inches(2.05), LIGHT, BORDER)
textbox(s, Inches(7.25), Inches(2.12), Inches(5.35), Inches(1.8),
        "máx  Σ Scoreᵢ · yᵢ\n"
        "s.a.  Σ yᵢ = 15\n"
        "       Σ costo_máxᵢ · yᵢ ≤ US$ 3.450.000\n"
        "       6 ≤ Σ animᵢ · yᵢ ≤ 10\n"
        "       cuotas de género, país, idioma y región\n"
        "       yᵢ ∈ {0,1}",
        size=13.5, color=DARK, spacing=1.15)
bullets(s, Inches(7.05), Inches(4.2), Inches(5.7), Inches(2.0), [
    ("Solver:", "scipy.optimize.milp (HiGHS), 480 binarias, gap 0."),
    ("Costo:", "costo máximo; el central se reporta como esperado."),
    ("Por qué:", "el presupuesto es duro y el costo es incierto."),
], size=12.5)
add_notes(
    s,
    "El método tiene dos capas. Primero un índice que normaliza cada variable entre 0 y 100 sobre los 880 candidatos y combina "
    "45% audiencia, 30% cultura y 25% viabilidad. Los pesos son una decisión de política, y se prueban después. "
    "Segundo, un programa entero mixto que maximiza la suma de scores sujeto a 15 títulos, presupuesto de producción de 3,45 millones "
    "y cuotas de diversidad. Se usa costo máximo porque el presupuesto es un límite duro; el costo central se reporta como escenario esperado.",
)

# ---------------------------------------------------------------------------
# 5. Portafolio
# ---------------------------------------------------------------------------
s = base_slide(prs, "04 · Portafolio", "15 cortos: 10 animados y 5 de acción real", 5)
kpi(s, Inches(0.6), Inches(1.5), Inches(2.95), Inches(1.0), money(ev["costo_produccion_max"]), "producción máxima", ORANGE, 18)
kpi(s, Inches(3.7), Inches(1.5), Inches(2.95), Inches(1.0), money(ev["promocion"]), "promoción", TEAL, 18)
kpi(s, Inches(6.8), Inches(1.5), Inches(2.95), Inches(1.0), money(ev["costo_total_max"]), "total máximo", NAVY, 18)
kpi(s, Inches(9.9), Inches(1.5), Inches(2.83), Inches(1.0), money(pf.PRESUPUESTO_TOTAL - ev["costo_total_max"]), "holgura", GOLD, 18)

rows = []
for i, (_, r) in enumerate(sel.sort_values("score_base", ascending=False).iterrows(), start=1):
    rows.append([str(i), corto(r["titulo"]), r["pais"], r["genero"], r["tecnica"],
                 money(r["costo_max"])])
tabla(s, ["#", "Título", "País", "Género", "Técnica", "Costo máx."], rows,
      Inches(0.6), Inches(2.72), Inches(8.35), Inches(4.02),
      col_widths=[4, 40, 15, 16, 15, 18], font=8.6, header_font=9, row_h=Inches(0.25))

# panel derecho
rect(s, Inches(9.18), Inches(2.72), Inches(3.57), Inches(4.02), LIGHT, BORDER)
textbox(s, Inches(9.38), Inches(2.86), Inches(3.2), Inches(0.35), "Diversidad resultante", size=14, bold=True, color=NAVY)
textbox(s, Inches(9.38), Inches(3.22), Inches(3.2), Inches(2.45),
        f"9 géneros (solo 2/15 Familia)\n11 países · 7 idiomas · 5 regiones\n\n"
        f"LATAM 4 · Asia-Pac. 4\nEuropa 4 · África 1\nNorteamérica 2\n\n"
        f"Formato corto: {num(ev['minutos_totales'])} min totales",
        size=12, color=DARK, spacing=1.12)
rect(s, Inches(9.38), Inches(5.75), Inches(3.15), Inches(0.8), RGBColor(0xFF, 0xF5, 0xEF))
textbox(s, Inches(9.52), Inches(5.83), Inches(2.9), Inches(0.64),
        "No es el top 15 de audiencia: el MILP sustituye títulos para cumplir cuotas y presupuesto.",
        size=9.5, color=DARK)
add_notes(
    s,
    "El portafolio tiene 15 cortos: 10 animados y 5 de acción real. El costo máximo de producción es 3.392.488; "
    "con 550.000 de promoción, el total máximo es 3.942.488 y deja 57.512 de holgura. "
    "La diversidad no es un adorno: 9 géneros, 11 países, 7 idiomas y 5 regiones. América Latina aporta 4 títulos, Asia-Pacífico 4, "
    "Europa 4, África 1 y Norteamérica 2. La tabla está ordenada por score, no por audiencia: no es el top 15 de audiencia.",
)

# ---------------------------------------------------------------------------
# 6. Canal
# ---------------------------------------------------------------------------
s = base_slide(prs, "05 · Canal", "Plataforma propia gana en alcance ajustado por riesgo", 6)
textbox(s, Inches(0.6), Inches(1.5), Inches(6.3), Inches(0.72),
        "El alcance bruto premia a distribución internacional, pero su tasa de éxito es solo 21%. "
        "El alcance ajustado multiplica por la probabilidad de éxito.",
        size=12.5, color=GRAY)
kpi(s, Inches(0.6), Inches(2.35), Inches(2.95), Inches(1.05), num(propia["alcance_bruto"]), "bruto · propia", NAVY, 17)
kpi(s, Inches(3.7), Inches(2.35), Inches(2.95), Inches(1.05), num(propia["alcance_ajustado_riesgo"]), "ajustado · propia", TEAL, 17)
kpi(s, Inches(0.6), Inches(3.55), Inches(2.95), Inches(1.05), num(inter["alcance_bruto"]), "bruto · internacional", NAVY, 17)
kpi(s, Inches(3.7), Inches(3.55), Inches(2.95), Inches(1.05), num(inter["alcance_ajustado_riesgo"]), "ajustado · internacional", ORANGE, 17)
rect(s, Inches(0.6), Inches(4.85), Inches(6.05), Inches(1.35), RGBColor(0xFF, 0xF5, 0xEF), RGBColor(0xF0, 0xD4, 0xC8))
textbox(s, Inches(0.8), Inches(4.97), Inches(5.7), Inches(1.12),
        f"Punto de quiebre: si la tasa de éxito de plataforma propia cae bajo {num(stasa['punto_quiebre']*100, 1)}%, "
        "distribución internacional la supera. Es el supuesto más crítico.",
        size=12.5, color=DARK, spacing=1.1)
imagen(s, ROOT / "images" / "09_canal.png", Inches(6.95), Inches(1.5), Inches(5.8), Inches(4.35))
textbox(s, Inches(6.95), Inches(5.95), Inches(5.8), Inches(0.5),
        "Reoptimizar por canal mantiene el orden: no es un artefacto de aplicar el mismo portafolio.",
        size=10, color=GRAY)
add_notes(
    s,
    "Aquí está la comparación que importa. Con el mismo portafolio, plataforma propia logra 6,52 millones de alcance bruto "
    "y 2,93 millones ajustado por riesgo. Distribución internacional logra más alcance bruto, 7,39 millones, pero solo 1,55 millones ajustado, "
    "porque su tasa de éxito es 21% frente a 45%. El punto de quiebre es 23,8%: si la tasa de propia cae por debajo, la recomendación se invierte. "
    "Ese es el supuesto que un evaluador debería presionar.",
)

# ---------------------------------------------------------------------------
# 7. Alternativa y sensibilidades
# ---------------------------------------------------------------------------
s = base_slide(prs, "06 · Alternativa", "El ancla de catálogo no se sostiene", 7)
filas_comp = []
for _, r in comp.iterrows():
    if r["factible"]:
        filas_comp.append([r["estrategia"], num(r["audiencia_base"]),
                           num(r["alcance_ajustado_riesgo"]), num(r["valor_cultural_promedio"], 1),
                           num(r["viabilidad_promedio"], 1), money(r["costo_total_max"])])
    else:
        filas_comp.append([r["estrategia"], "—", "—", "—", "—", "No cabe"])
tabla(s, ["Estrategia", "Audiencia", "Alcance ajust.", "Cultural", "Viabilidad", "Costo total"],
      filas_comp, Inches(0.6), Inches(1.55), Inches(7.6), Inches(1.7),
      col_widths=[34, 15, 17, 11, 11, 16], font=9.5, header_font=9.5)

textbox(s, Inches(0.6), Inches(3.45), Inches(7.6), Inches(0.35), "Prueba de infactibilidad", size=15, bold=True, color=NAVY)
rect(s, Inches(0.6), Inches(3.85), Inches(7.6), Inches(1.05), RGBColor(0xFF, 0xF5, 0xEF), RGBColor(0xF0, 0xD4, 0xC8))
textbox(s, Inches(0.78), Inches(3.95), Inches(7.25), Inches(0.9),
        f"Ancla confiable más barata: “{ancla_barata['titulo']}” ({money(ancla_barata['costo_max'])}; "
        f"{num(ancla_barata['votos_numero_fuente'])} votos) + 14 cortos más baratos ({money(catorce['costo_max'].sum())}) "
        f"= {money(suma_min)}. Déficit: {money(deficit)}.",
        size=11, color=DARK, spacing=1.05)
textbox(s, Inches(0.6), Inches(5.05), Inches(7.6), Inches(1.6),
        f"Para que el ancla cupiera, su costo máximo tendría que bajar a ~{money(umbral)} (≈3,7% menos). "
        "De las 10 anclas que caben individualmente, solo 3 permiten completar 14 cortos con cuotas, y las tres tienen menos de 50 votos. "
        "El óptimo con ancla baja la audiencia 30% y la viabilidad de 79,8 a 59,6.",
        size=11.5, color=GRAY, spacing=1.12)
imagen(s, ROOT / "images" / "11_ancla.png", Inches(8.45), Inches(1.55), Inches(4.3), Inches(2.25))
textbox(s, Inches(8.45), Inches(3.9), Inches(4.3), Inches(0.35), "Sensibilidad de pesos", size=15, bold=True, color=NAVY)
pesos_rows = []
for _, r in spesos[spesos["factible"]].iterrows():
    pesos_rows.append([r["etiqueta"].replace("\n", " "),
                       num(r["audiencia_base"]), num(r["viabilidad_promedio"], 1),
                       f"{num(r['coincidencia_con_base'], 0)}%"])
tabla(s, ["Escenario", "Audiencia", "Viab.", "Coinc."], pesos_rows,
      Inches(8.45), Inches(4.3), Inches(4.3), Inches(1.85),
      col_widths=[34, 26, 18, 20], font=9, header_font=9, row_h=Inches(0.3))
textbox(s, Inches(8.45), Inches(6.25), Inches(4.3), Inches(0.55),
        "Los pesos cambian el balance, no la estrategia.",
        size=10, color=GRAY)
add_notes(
    s,
    "La alternativa era comprar un título de catálogo como ancla de marca y completar con 14 cortos. No se sostiene. "
    "El ancla confiable más barata es Missing Link: cuesta 2,95 millones máximo y los 14 cortos más baratos suman 605.717; "
    "el total supera el presupuesto de producción en 107.787. Para que cupiera, su costo tendría que bajar a 2,84 millones, 3,7% menos. "
    "Solo 3 anclas permiten completar 14 cortos con cuotas, y las tres tienen menos de 50 votos. El óptimo con ancla baja la audiencia 30% y la viabilidad a 59,6. "
    "La sensibilidad de pesos muestra que la estrategia de 15 cortos se mantiene: lo que cambia es el balance.",
)

# ---------------------------------------------------------------------------
# 8. Recomendación
# ---------------------------------------------------------------------------
s = base_slide(prs, "07 · Cierre", "Recomendación y próximos pasos", 8)
textbox(s, Inches(0.6), Inches(1.5), Inches(8.4), Inches(0.4), "La decisión", size=17, bold=True, color=NAVY)
bullets(s, Inches(0.6), Inches(1.95), Inches(8.4), Inches(2.5), [
    ("Producir", "15 cortos nuevos: 10 animados y 5 de acción real."),
    ("Asignar", "US$ 3.392.488 de producción máxima y US$ 550.000 a promoción."),
    ("Distribuir", "en plataforma propia; total máximo US$ 3.942.488 y holgura US$ 57.512."),
    ("Mantener", "las cuotas: cuestan solo 0,8% de audiencia y ganan cobertura."),
], size=14)
textbox(s, Inches(0.6), Inches(4.55), Inches(8.4), Inches(0.4), "Disparadores de revisión", size=17, bold=True, color=NAVY)
bullets(s, Inches(0.6), Inches(5.0), Inches(8.4), Inches(1.6), [
    ("Canal:", "revisar si la tasa de éxito propia cae bajo 23,8%."),
    ("Costo:", "recortar o reasignar si el sobrecosto supera 1,5%."),
    ("Ancla:", "solo reconsiderar si un título confiable baja a ~US$ 2,84 M."),
], size=13)
rect(s, Inches(9.25), Inches(1.5), Inches(3.5), Inches(5.05), NAVY)
textbox(s, Inches(9.5), Inches(1.7), Inches(3.0), Inches(0.35), "EN UNA FRASE", size=10, bold=True, color=GOLD)
textbox(s, Inches(9.5), Inches(2.12), Inches(3.1), Inches(2.3),
        "15 cortos nuevos, diversos y costeados en el escenario pesimista, distribuidos donde la probabilidad de éxito es mayor.",
        size=16, bold=True, color=WHITE, spacing=1.15)
rect(s, Inches(9.5), Inches(4.65), Inches(1.2), Inches(0.05), GOLD, radius=False)
textbox(s, Inches(9.5), Inches(4.85), Inches(3.0), Inches(1.5),
        f"Audiencia base {num(ev['audiencia_base'])}\n"
        f"Alcance ajustado {num(ev['alcance_ajustado_riesgo'])}\n"
        f"Cultural {num(ev['valor_cultural_promedio'], 1)} · Viabilidad {num(ev['viabilidad_promedio'], 1)}",
        size=10.5, color=RGBColor(0xD7, 0xE0, 0xE8), spacing=1.25)
add_notes(
    s,
    "Cerrar con la decisión y los disparadores. Producir 15 cortos nuevos, 10 animados y 5 de acción real; asignar 3.392.488 de producción máxima "
    "y 550.000 a promoción en plataforma propia; total máximo 3.942.488 con 57.512 de holgura. Mantener las cuotas de diversidad. "
    "Revisar el canal si la tasa de éxito propia cae bajo 23,8%; recortar o reasignar si el sobrecosto supera 1,5%; "
    "y no comprar un ancla de catálogo salvo que un título confiable baje a 2,84 millones y demuestre aportar audiencia y viabilidad. "
    "Cerrar recordando que las métricas son SIM y que el valor del trabajo está en la lógica de decisión, no en los números como pronóstico.",
)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"PPTX: {OUT}")
print(f"Diapositivas: {len(prs.slides)}")
print(f"Tamaño: {OUT.stat().st_size / 1024:.0f} KB")
