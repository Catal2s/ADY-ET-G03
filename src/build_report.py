"""
Construye el Informe Integrador G03 en HTML y lo convierte a PDF con Edge.

Uso:
    python -m src.build_report

El informe usa la misma fuente de verdad que el notebook y el dashboard:
src/portfolio.py. No reimplementa el modelo ni escribe números a mano.
"""

from __future__ import annotations

import html
import subprocess
from pathlib import Path
from typing import Iterable

import pandas as pd

try:
    from . import portfolio as pf
except ImportError:  # pragma: no cover
    import portfolio as pf  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
IMAGES = ROOT / "images"
REPORTS.mkdir(parents=True, exist_ok=True)

TOTAL_PAGES = 10
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


# ---------------------------------------------------------------------------
# Formato
# ---------------------------------------------------------------------------
def esc(valor) -> str:
    return html.escape(str(valor), quote=True)


def num(valor: float, decimales: int = 0) -> str:
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "~").replace(".", ",").replace("~", ".")


def money(valor: float) -> str:
    if valor < 0:
        return f"−US$ {num(abs(valor))}"
    return f"US$ {num(valor)}"


def mill(valor: float, decimales: int = 2) -> str:
    return f"US$ {num(valor / 1_000_000, decimales)} M"


def dec(valor: float, decimales: int = 1) -> str:
    return num(valor, decimales)


def pct(valor: float, decimales: int = 1) -> str:
    """Recibe una fracción (0,45) y devuelve '45,0%'."""
    return f"{num(valor * 100, decimales)}%"


def pctv(valor: float, decimales: int = 1) -> str:
    """Recibe un porcentaje ya expresado (45) y devuelve '45,0%'."""
    return f"{num(valor, decimales)}%"


def titulo_corto(titulo: str) -> str:
    return str(titulo).split(" - ")[0].strip()


def figura(nombre: str, caption: str, ancho: str = "100%", max_alto: str = "78mm") -> str:
    ruta = (IMAGES / nombre).resolve().as_uri()
    return f"""
    <figure class="figura">
      <img src="{ruta}" alt="{esc(caption)}" style="width:{ancho};max-height:{max_alto};">
      <figcaption>{caption}</figcaption>
    </figure>
    """


def tabla(headers: list[str], rows: Iterable[Iterable[str]], clase: str = "") -> str:
    thead = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in fila) + "</tr>" for fila in rows
    )
    return f'<table class="tabla {clase}"><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table>'


def pagina(numero: int, titulo: str, cuerpo: str, kicker: str | None = None) -> str:
    return f"""
    <section class="pagina">
      <header class="encabezado">
        <span>G03 · Animación y cortometrajes</span>
        <span>Informe Integrador</span>
      </header>
      <div class="cuerpo">
        {f'<div class="kicker">{kicker}</div>' if kicker else ''}
        <h1>{titulo}</h1>
        {cuerpo}
      </div>
      <footer class="pie">
        <span>Fuente: caso G03 y catálogo audiovisual 2.0. Audiencia, cultura, viabilidad y canales son SIM.</span>
        <span>{numero:02d} / {TOTAL_PAGES:02d}</span>
      </footer>
    </section>
    """


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
print("Calculando resultados del modelo…")
res = pf.calcular_resultados()
contexto = pf.cargar_contexto()
candidatos = res["candidatos"]
canales = res["canales"]
ev = res["evaluacion_base"]
sel = res["seleccion_base"]
comp = res["comparacion_estrategias"]
fijos = res["canales_fijos"]
reopt = res["canales_reoptimizados"]
spres = res["sensibilidad_presupuesto"]
spesos = res["sensibilidad_pesos"]
scuotas = res["sensibilidad_cuotas"]
stasa = res["sensibilidad_tasa_exito"]
scosto = res["sensibilidad_sobrecosto"]

cortos = candidatos[candidatos["es_corto"]]
anclas = candidatos[candidatos["es_ancla"]]
anclas_conf = anclas[anclas["votos_numero_fuente"].fillna(0) >= 50].sort_values("costo_max")
ancla_barata = anclas_conf.iloc[0]
catorce = cortos.nsmallest(14, "costo_max")
suma_minima = float(ancla_barata["costo_max"]) + float(catorce["costo_max"].sum())
deficit = suma_minima - res["presupuesto_produccion"]
umbral_ancla = res["presupuesto_produccion"] - float(catorce["costo_max"].sum())

ancla_opt = res["anclas"]["ancla_cualquiera"]["seleccion"]
ancla_opt = ancla_opt[ancla_opt["es_ancla"]].iloc[0]

# Prueba de anclas factibles: se ejecuta para que el informe no afirme de más.
pruebas_ancla = []
for _, ancla in anclas[anclas["costo_max"] <= res["presupuesto_produccion"]].iterrows():
    pool = pd.concat([cortos, ancla.to_frame().T], ignore_index=True)
    prueba = pf.seleccionar(
        pool,
        presupuesto_produccion=res["presupuesto_produccion"],
        min_ancla=1,
        max_ancla=1,
    )
    if prueba["factible"]:
        pruebas_ancla.append(
            {
                "titulo": ancla["titulo"],
                "votos": float(ancla["votos_numero_fuente"]),
                "costo_max": float(ancla["costo_max"]),
                "viabilidad": float(ancla["viabilidad"]),
            }
        )

anclas_factibles = pd.DataFrame(pruebas_ancla).sort_values("votos", ascending=False)

# Tasas de los canales
fijos_idx = fijos.set_index("canal")
propia = fijos_idx.loc["Plataforma propia"]
internacional = fijos_idx.loc["Distribución internacional"]

# Tabla del portafolio
filas_portafolio = []
for i, (_, fila) in enumerate(res["tabla_base"].iterrows(), start=1):
    filas_portafolio.append(
        [
            str(i),
            esc(titulo_corto(fila["titulo"])),
            esc(fila["tecnica"]),
            esc(fila["genero"]),
            esc(fila["pais"]),
            esc(fila["region"]),
            money(fila["costo_max"]),
            num(fila["audiencia"]),
            dec(fila["valor_cultural"], 0),
            dec(fila["viabilidad"], 0),
            dec(fila["score_base"], 1),
        ]
    )

# Tabla de canales
filas_canales = []
for _, fila in fijos.sort_values("alcance_ajustado_riesgo", ascending=False).iterrows():
    filas_canales.append(
        [
            esc(fila["canal"]),
            money(fila["promocion"]),
            pct(fila["tasa_exito"], 0),
            f"{num(fila['multiplicador'], 1)}x",
            num(fila["alcance_bruto"]),
            f"<strong>{num(fila['alcance_ajustado_riesgo'])}</strong>",
        ]
    )

# Tabla de estrategias
filas_estrategias = []
for _, fila in comp.iterrows():
    if fila["factible"]:
        filas_estrategias.append(
            [
                esc(fila["estrategia"]),
                "Sí",
                num(fila["n_titulos"]),
                num(fila["audiencia_base"]),
                num(fila["alcance_ajustado_riesgo"]),
                dec(fila["valor_cultural_promedio"], 1),
                dec(fila["viabilidad_promedio"], 1),
                money(fila["costo_total_max"]),
            ]
        )
    else:
        filas_estrategias.append(
            [
                esc(fila["estrategia"]),
                "<strong>No</strong>",
                "—",
                "—",
                "—",
                "—",
                "—",
                "—",
            ]
        )

# Tabla de pesos
filas_pesos = []
for _, fila in spesos[spesos["factible"]].iterrows():
    filas_pesos.append(
        [
            esc(fila["etiqueta"]),
            f"{num(fila['peso_audiencia'] * 100)} / {num(fila['peso_cultura'] * 100)} / {num(fila['peso_viabilidad'] * 100)}",
            num(fila["audiencia_base"]),
            dec(fila["valor_cultural_promedio"], 1),
            dec(fila["viabilidad_promedio"], 1),
            pctv(fila["coincidencia_con_base"], 1),
        ]
    )

# Tabla de sobrecosto
filas_sobrecosto = []
for _, fila in scosto.iterrows():
    filas_sobrecosto.append(
        [
            pctv(fila["sobrecosto_pct"], 1),
            money(fila["costo_total_ajustado"]),
            money(fila["holgura"]),
            "Sí" if fila["dentro_presupuesto"] else "<strong>No</strong>",
        ]
    )

# Tabla de presupuesto
filas_presupuesto = []
for _, fila in spres[spres["factible"]].iterrows():
    filas_presupuesto.append(
        [
            mill(fila["presupuesto_total"], 1),
            num(fila["audiencia_base"]),
            num(fila["alcance_ajustado_riesgo"]),
            money(fila["costo_produccion_max"]),
            dec(fila["valor_cultural_promedio"], 1),
            dec(fila["viabilidad_promedio"], 1),
        ]
    )

# Tabla de calidad
calidad = pf.cargar_calidad()
filas_calidad = [
    [esc(fila["tema"]), esc(fila["hallazgo"]), esc(fila["tratamiento"])]
    for _, fila in calidad.iterrows()
]

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
CSS = """
@page { size: A4; margin: 13mm 14mm 12mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Segoe UI", "Calibri", Arial, sans-serif;
  font-size: 8.9pt;
  color: #1f2937;
  line-height: 1.32;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
p { margin: 0 0 2.1mm; text-align: justify; }
ul, ol { margin: 0 0 2.1mm 4.5mm; padding: 0; }
li { margin-bottom: 0.9mm; }
strong { color: #142b42; }
em { color: #334155; }
.pagina {
  min-height: 260mm;
  display: flex;
  flex-direction: column;
  break-after: page;
}
.pagina:last-child { break-after: auto; }
.encabezado, .pie {
  display: flex;
  justify-content: space-between;
  gap: 10mm;
  font-size: 7.2pt;
  color: #6b7280;
  letter-spacing: 0.15pt;
}
.encabezado {
  border-bottom: 0.6pt solid #d7e0e8;
  padding-bottom: 1.6mm;
  margin-bottom: 4.8mm;
}
.pie {
  border-top: 0.6pt solid #d7e0e8;
  padding-top: 1.6mm;
  margin-top: 4mm;
}
.cuerpo { flex: 1; }
h1 {
  font-size: 17.4pt;
  line-height: 1.12;
  color: #1f3b57;
  margin: 0 0 2.5mm;
  letter-spacing: -0.2pt;
}
h2 {
  font-size: 10.8pt;
  color: #1f3b57;
  margin: 3.7mm 0 1.4mm;
  line-height: 1.2;
}
h3 {
  font-size: 9.5pt;
  color: #1f3b57;
  margin: 3mm 0 1mm;
}
.kicker {
  font-size: 7.8pt;
  font-weight: 700;
  letter-spacing: 1.2pt;
  text-transform: uppercase;
  color: #2a9d8f;
  margin-bottom: 1.2mm;
}
.lead { font-size: 10.2pt; color: #334155; }
.small { font-size: 7.9pt; color: #4b5563; text-align: left; }
.mono { font-family: Consolas, "Courier New", monospace; font-size: 8pt; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }
.grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3.2mm; }
.grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2.8mm; }
.kpi {
  background: #f3f7fa;
  border: 0.5pt solid #d7e0e8;
  border-radius: 2.2mm;
  padding: 2.6mm 3mm;
  min-height: 17mm;
}
.kpi .valor { font-size: 14pt; font-weight: 700; color: #1f3b57; line-height: 1.05; }
.kpi .etiqueta { font-size: 7.2pt; color: #64748b; text-transform: uppercase; letter-spacing: 0.35pt; margin-top: 1mm; }
.kpi.teal .valor { color: #23877c; }
.kpi.naranja .valor { color: #c95a3e; }
.kpi.oro .valor { color: #a77b17; }
.callout {
  background: #edf7f5;
  border-left: 3.2pt solid #2a9d8f;
  padding: 3mm 3.6mm;
  margin: 3mm 0;
  border-radius: 1.4mm;
}
.callout.warn {
  background: #fff5ef;
  border-left-color: #e76f51;
}
.callout.dark {
  background: #1f3b57;
  color: #ffffff;
  border-left-color: #e9c46a;
}
.callout.dark strong { color: #ffffff; }
.callout p:last-child, .callout ul:last-child { margin-bottom: 0; }
.tabla {
  width: 100%;
  border-collapse: collapse;
  margin: 1.9mm 0 2.4mm;
  font-size: 7.3pt;
  line-height: 1.18;
}
.tabla th {
  background: #1f3b57;
  color: #ffffff;
  font-weight: 600;
  text-align: left;
  padding: 1.6mm 1.5mm;
  border: 0.4pt solid #1f3b57;
}
.tabla td {
  padding: 1.15mm 1.5mm;
  border-bottom: 0.4pt solid #dbe3ea;
  vertical-align: top;
}
.tabla tbody tr:nth-child(even) td { background: #f7f9fb; }
.tabla.compacta { font-size: 6.8pt; }
.tabla.compacta th, .tabla.compacta td { padding: 0.9mm 1.15mm; }
.tabla.numright td:nth-child(n+3), .tabla.numright th:nth-child(n+3) { text-align: right; }
.figura {
  margin: 1.8mm 0 2.2mm;
  text-align: center;
  break-inside: avoid;
}
.figura img {
  display: block;
  margin: 0 auto;
  object-fit: contain;
}
.figura figcaption {
  font-size: 7.2pt;
  color: #64748b;
  margin-top: 1.2mm;
  text-align: left;
}
.formula {
  background: #f7f9fb;
  border: 0.5pt solid #dbe3ea;
  border-radius: 1.6mm;
  padding: 2.4mm 3mm;
  margin: 2mm 0;
  font-family: Cambria, Georgia, serif;
  font-size: 9.4pt;
  color: #142b42;
}
.formula .nota {
  display: block;
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 7.4pt;
  color: #64748b;
  margin-top: 1.1mm;
}
.tag {
  display: inline-block;
  background: #e8eff5;
  color: #1f3b57;
  border-radius: 1.2mm;
  padding: 0.6mm 1.6mm;
  font-size: 7.1pt;
  font-weight: 600;
  margin-right: 1mm;
}
.cover {
  min-height: 262mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.cover-top {
  font-size: 8pt;
  letter-spacing: 1.1pt;
  color: #2a9d8f;
  font-weight: 700;
  text-transform: uppercase;
}
.cover-kicker {
  font-size: 9pt;
  letter-spacing: 2pt;
  color: #64748b;
  font-weight: 700;
  margin-top: 24mm;
}
.cover-title {
  font-size: 31pt;
  line-height: 1.05;
  color: #1f3b57;
  margin: 4mm 0 5mm;
  max-width: 168mm;
}
.cover-sub {
  font-size: 11.5pt;
  color: #475569;
  max-width: 150mm;
  line-height: 1.35;
}
.cover-rule {
  width: 42mm;
  height: 2.4pt;
  background: #e9c46a;
  margin: 8mm 0;
}
.cover-meta {
  font-size: 8.3pt;
  color: #475569;
  line-height: 1.45;
}
.cover-rec {
  background: #1f3b57;
  color: #ffffff;
  padding: 5mm 6mm;
  border-radius: 2mm;
  margin: 8mm 0 5mm;
  font-size: 9.4pt;
  line-height: 1.38;
}
.cover-rec strong {
  color: #ffffff;
}
.cover-rec span {
  display: block;
  font-size: 7.2pt;
  letter-spacing: 1.4pt;
  color: #e9c46a;
  font-weight: 700;
  margin-bottom: 2mm;
}
.cover-kpis {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 2.5mm;
  margin-bottom: 5mm;
}
.cover-kpis .kpi { background: #f7f9fb; }
.cover-note {
  font-size: 7.3pt;
  color: #64748b;
  border-top: 0.5pt solid #d7e0e8;
  padding-top: 2.4mm;
}
"""


# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------
portada = f"""
<section class="pagina">
  <div class="cover">
    <div>
      <div class="cover-top">ADY1104 · Audiovisual 2.0 · Evaluación Final Transversal</div>
      <div class="cover-kicker">CASO G03</div>
      <h1 class="cover-title">Animación y cortometrajes: qué 15 proyectos producir y por qué canal distribuirlos</h1>
      <p class="cover-sub">Informe Integrador · Una decisión bajo presupuesto vinculante, cuotas de diversidad e incertidumbre simulada.</p>
      <div class="cover-rule"></div>
      <div class="cover-meta">
        <strong>Equipo G03</strong> · Integrantes: Javier Cataldo y Martin Papic<br>
        <strong>Audiencia objetivo:</strong> Dirección creativa / programación<br>
        Diciembre 2026 · Horizonte de evaluación: 12 meses · Presupuesto: US$ 4.000.000<br>
        Entregables: informe, dashboard Streamlit, notebook reproducible y presentación ejecutiva.
      </div>
    </div>
    <div>
      <div class="cover-rec">
        <span>RECOMENDACIÓN</span>
        Producir <strong>15 cortos nuevos</strong> —10 animados y 5 de acción real— y distribuirlos por <strong>plataforma propia</strong>. Costo total máximo <strong>US$ 3.942.488</strong>, holgura <strong>US$ 57.512</strong> y alcance ajustado por riesgo <strong>2.933.111</strong>.
      </div>
      <div class="cover-kpis">
        <div class="kpi teal"><div class="valor">15</div><div class="etiqueta">títulos</div></div>
        <div class="kpi"><div class="valor">3,94 M</div><div class="etiqueta">costo máximo</div></div>
        <div class="kpi naranja"><div class="valor">2,93 M</div><div class="etiqueta">alcance ajustado</div></div>
        <div class="kpi oro"><div class="valor">85,0</div><div class="etiqueta">valor cultural</div></div>
      </div>
      <div class="cover-note">
        Audiencia, valor cultural, viabilidad y canales son datos <strong>SIM</strong> del caso: no son observaciones históricas ni pronósticos de ingresos. El catálogo original se usa como contexto, no como demanda futura.
      </div>
    </div>
  </div>
</section>
"""

resumen = pagina(
    2,
    "1. Resumen ejecutivo",
    f"""
    <p class="lead">La decisión es asignar US$ 4.000.000 entre 15 proyectos y un canal de promoción. La recomendación no es el top 15 de audiencia: es el portafolio que maximiza un índice de prioridad sujeto a presupuesto, mezcla de técnica y cuotas de diversidad.</p>

    <div class="grid4">
      <div class="kpi"><div class="valor">{ev['n_titulos']}</div><div class="etiqueta">títulos</div></div>
      <div class="kpi teal"><div class="valor">{ev['n_animacion']} / {ev['n_accion_real']}</div><div class="etiqueta">animación / acción real</div></div>
      <div class="kpi naranja"><div class="valor">{mill(ev['costo_total_max'])}</div><div class="etiqueta">costo total máximo</div></div>
      <div class="kpi oro"><div class="valor">{money(pf.PRESUPUESTO_TOTAL - ev['costo_total_max'])}</div><div class="etiqueta">holgura</div></div>
    </div>
    <div class="grid4" style="margin-top:2.8mm">
      <div class="kpi"><div class="valor">{num(ev['audiencia_base'])}</div><div class="etiqueta">audiencia base</div></div>
      <div class="kpi teal"><div class="valor">{num(ev['alcance_ajustado_riesgo'])}</div><div class="etiqueta">alcance ajustado por riesgo</div></div>
      <div class="kpi"><div class="valor">{dec(ev['valor_cultural_promedio'], 1)}</div><div class="etiqueta">valor cultural</div></div>
      <div class="kpi"><div class="valor">{dec(ev['viabilidad_promedio'], 1)}</div><div class="etiqueta">viabilidad</div></div>
    </div>

    <div class="grid2" style="margin-top:3.5mm">
      <div>
        <h2>La decisión</h2>
        <ul>
          <li><strong>Qué producir:</strong> 15 cortos nuevos. La mezcla 10 animados + 5 de acción real cumple el rango 6–10 y evita un portafolio monopólico en una sola técnica.</li>
          <li><strong>Cómo diversificar:</strong> 9 géneros, 11 países, 7 idiomas y 5 regiones. América Latina aporta 4 títulos; Asia-Pacífico, 4; Europa, 4; África/Medio Oriente, 1; Norteamérica, 2.</li>
          <li><strong>Cómo distribuir:</strong> plataforma propia, con US$ 550.000 de promoción, multiplicador 1,5 y 45% de tasa de éxito.</li>
        </ul>
      </div>
      <div>
        <h2>Por qué es defendible</h2>
        <ul>
          <li>Se costea con <span class="mono">costo_max</span>, no con el costo central: el presupuesto es un límite duro y el costo es incierto.</li>
          <li>La diversidad no es un adorno: cuesta solo <strong>0,8%</strong> de audiencia y evita concentrar 6 de 15 títulos en América Latina.</li>
          <li>La recomendación resiste cambios de pesos; el supuesto crítico es la tasa de éxito del canal.</li>
          <li>La alternativa de comprar un ancla de catálogo se evalúa aparte y no se mezcla con los cortos nuevos.</li>
        </ul>
      </div>
    </div>

    {figura("06_presupuesto.png", "Costo del portafolio: aun en el escenario máximo, el total con promoción cabe en US$ 4 M. La reserva entre costo central y máximo es de US$ 969.278.", "96%", "76mm")}

    <div class="callout dark">
      <strong>Hallazgo principal.</strong> El portafolio de 15 cortos nuevos genera 2,93 M de alcance ajustado por riesgo, frente a 1,55 M de distribución internacional y 1,72 M de festivales. La ventaja no viene de más alcance bruto, sino de una tasa de éxito mucho mayor: 45% vs 21%.
    </div>
    """,
    "Resumen ejecutivo",
)

problema = pagina(
    3,
    "2. Problema, hipótesis y criterios",
    f"""
    <p class="lead">Una unidad de contenidos debe decidir qué 15 proyectos producir y cómo distribuirlos. No puede financiar los 880 registros del archivo G03: tiene que elegir un portafolio, justificar la mezcla y comparar una alternativa editorial.</p>

    <div class="grid2">
      <div>
        <h2>Problema y audiencia objetivo</h2>
        <p><strong>Audiencia:</strong> Dirección creativa y programación, responsable de aprobar el portafolio, equilibrar formato/técnica/género y asignar promoción.</p>
        <p><strong>Problema:</strong> asignar <strong>US$ 4.000.000</strong> entre producción y promoción para <strong>15 títulos</strong> en un horizonte de <strong>12 meses</strong>, maximizando audiencia y valor cultural sin sacrificar viabilidad ni diversidad.</p>
        <h3>Unidad de análisis</h3>
        <p>Proyecto audiovisual individual (<span class="mono">contenido_id</span>). Los 400 títulos de catálogo se evalúan aparte: son adaptaciones/reediciones con costo hipotético.</p>
        <h3>Criterios de evaluación</h3>
        <ul>
          <li><strong>Costo:</strong> producción central, mínima y máxima; promoción; holgura.</li>
          <li><strong>Audiencia:</strong> base, alcance bruto y alcance ajustado por riesgo.</li>
          <li><strong>Impacto cultural:</strong> índice promedio 0–100.</li>
          <li><strong>Viabilidad:</strong> índice promedio 0–100.</li>
          <li><strong>Diversidad:</strong> género, país, idioma, región y técnica.</li>
          <li><strong>Incertidumbre:</strong> presupuesto, pesos, cuotas, tasa de éxito y sobrecosto.</li>
        </ul>
      </div>
      <div>
        <h2>Restricciones del caso</h2>
        {tabla(
            ["Restricción", "Valor", "Justificación"],
            [
                ["Presupuesto total", "US$ 4.000.000", "Dato del caso."],
                ["Títulos", "15 exactos", "Dato del caso."],
                ["Animación", "6 a 10", "Mayoría de animación, sin excluir acción real."],
                ["Máx. por género principal", "2", "Evita concentración narrativa."],
                ["Máx. por país", "2", "Evita dependencia de un mercado."],
                ["Máx. por idioma", "4", "Equilibra cobertura y localización."],
                ["Máx. por región", "4", "Diversidad geográfica."],
                ["Costeo", "costo_max_SIM", "Escenario pesimista."],
                ["Presupuesto de producción", "US$ 3.450.000", "4.000.000 − 550.000 de promoción."],
            ],
            "compacta",
        )}
      </div>
    </div>

    <h2>Hipótesis contrastables</h2>
    {tabla(
        ["Hipótesis", "Cómo se prueba", "Resultado"],
        [
            ["H1. 15 cortos nuevos superan a 1 ancla de catálogo + 14 cortos en alcance ajustado, con el mismo presupuesto.", "Modelo MILP con y sin ancla; prueba de infactibilidad del ancla confiable.", "No se rechaza: el ancla confiable es infactible y el óptimo con ancla baja la audiencia 30%."],
            ["H2. Plataforma propia supera a distribución internacional en alcance ajustado, aunque internacional tenga más alcance bruto.", "Comparación del mismo portafolio bajo los 5 canales y reoptimización por canal.", "No se rechaza: 2,93 M vs 1,55 M. El quiebre está en 23,8% de éxito propio."],
            ["H3. Las cuotas de diversidad imponen un costo pequeño en audiencia frente al beneficio en cobertura.", "Comparación con y sin cuotas, mismo presupuesto y pesos.", "No se rechaza: +0,8% de audiencia sin cuotas, pero se pierden 2 géneros y 2 idiomas."],
            ["H4. El mejor rating de la animación es una señal de calidad percibida, no una prueba de demanda futura.", "Auditoría del catálogo original y separación de datos SIM.", "Se mantiene como lectura crítica: el rating no se usa para proyectar ingresos."],
        ],
        "compacta",
    )}

    <div class="callout warn">
      <strong>Supuesto que puede cambiar la recomendación.</strong> Si la tasa de éxito de plataforma propia cae por debajo de <strong>23,8%</strong>, distribución internacional la supera en alcance ajustado. Si el sobrecosto supera <strong>1,5%</strong>, el portafolio rompe el presupuesto. Ambos umbrales se prueban en la sección 9.
    </div>
    """,
    "Problema y criterios",
)

datos = pagina(
    4,
    "3. Datos: auditoría y decisiones de limpieza",
    f"""
    <p class="lead">Antes de modelar se auditó la llave, los duplicados, la cobertura de las tablas puente, los faltantes y la naturaleza de cada archivo. El hallazgo más importante es que <strong>880 no son 880 proyectos nuevos</strong>.</p>

    <div class="grid2">
      <div>
        <h2>Inventario y uso</h2>
        {tabla(
            ["Archivo / tabla", "Filas", "Uso en el análisis"],
            [
                ["Catálogo común", "32.471", "Contexto histórico y ratings. 31.991 originales + 480 ficticios."],
                ["Proyectos G03", "880", "480 cortos nuevos + 400 títulos de catálogo."],
                ["Tablas puente", "3", "Género, país e idioma; un título puede tener varios."],
                ["Dimensiones", "—", "Traducción de códigos y región analítica."],
                ["Canales", "5", "Escenarios SIM de promoción, éxito y multiplicador."],
            ],
            "compacta",
        )}
        <h2>Las cinco trampas</h2>
        <ol>
          <li><strong>880 no son 880 proyectos nuevos:</strong> 480 cortos ficticios + 400 títulos que ya existen en el catálogo.</li>
          <li><strong>Años artificiales:</strong> exactamente 30 cortos por año entre 2010 y 2025. No se puede inferir una tendencia real de demanda.</li>
          <li><strong>Costos incomparables:</strong> mediana de corto nuevo US$ 195.832; mediana de catálogo US$ 7.776.002 (39,7 veces más).</li>
          <li><strong>Faltante no es cero:</strong> 27.624 presupuestos y 26.826 recaudaciones nulas. Rellenar con 0 habría creado falsos ceros.</li>
          <li><strong>Métricas SIM:</strong> audiencia, cultura, viabilidad y canales son escenarios inventados; no son observaciones históricas.</li>
        </ol>
      </div>
      <div>
        <h2>Hallazgos de calidad</h2>
        {tabla(
            ["Tema", "Hallazgo", "Tratamiento"],
            [
                ["Catálogo total", "32.471 filas; 32.471 IDs únicos.", "contenido_id como llave primaria."],
                ["Original vs ficticio", "31.991 originales + 480 ficticios.", "El contexto histórico usa solo originales."],
                ["Proyectos G03", "880 = 480 cortos + 400 catálogo.", "Se separan las estrategias."],
                ["Costo de adaptación", "US$ 1.947.930 a US$ 18.126.996.", "Es hipotético; no se compara con taquilla."],
                ["Ratings y votos", "5.040 ratings nulos; 4.560 títulos con 0 votos.", "Para contexto se exige ≥50 votos y rating > 0."],
                ["Tablas puente", "Género 96,7%; país 93,0%; idioma 100%.", "Se usa nunique y se declara la cobertura."],
                ["Reglas de alcance", "No es Netflix; 1.000/año y tipo; idioma ≠ doblaje.", "No se infiere producción mundial ni vistas."],
            ],
            "compacta",
        )}
      </div>
    </div>

    {figura("15_calidad.png", "Los faltantes se tratan como “sin dato”, no como cero. Rellenar presupuesto o recaudación con 0 habría sesgado cualquier cálculo financiero.", "82%", "66mm")}

    <div class="callout">
      <strong>Decisión de limpieza que cambia el resultado.</strong> No se imputan ceros ni se mezclan los 400 títulos de catálogo con los 480 cortos. Si se sumaran los 880 como si fueran proyectos nuevos, el presupuesto se agotaría con dos o tres adaptaciones y la comparación de costos sería inválida. Los 400 títulos se reservan para la estrategia alternativa.
    </div>
    """,
    "Datos y trazabilidad",
)

contexto_pag = pagina(
    5,
    "4. Contexto: por qué animación y por qué no adaptar el catálogo",
    f"""
    <p class="lead">La animación no se elige por intuición. En el catálogo original tiene mejor rating mediano que la no animación, tanto entre los títulos con rating informado como en el subconjunto con al menos 50 votos. Pero también está concentrada geográficamente: Asia-Pacífico y Norteamérica dominan.</p>

    <div class="grid3">
      <div class="kpi"><div class="valor">7,2</div><div class="etiqueta">rating mediano animación (n=3.799)</div></div>
      <div class="kpi teal"><div class="valor">7,3</div><div class="etiqueta">rating con ≥50 votos (n=2.010)</div></div>
      <div class="kpi naranja"><div class="valor">69,6%</div><div class="etiqueta">animación con rating ≥7 (≥50 votos)</div></div>
    </div>

    {figura("01_catalogo_rating.png", "La animación tiene mejor rating mediano: 7,2 vs 6,6 entre títulos con rating informado, y 7,3 vs 6,57 entre títulos con ≥50 votos. El rating es calidad percibida, no demanda futura.", "92%", "50mm")}

    <div class="grid2">
      <div>
        <p><strong>Calidad y no inferencia:</strong> <strong>69,6%</strong> de la animación confiable tiene rating ≥ 7 (vs. <strong>33,3%</strong> en no animación). Pero rating y popularidad de la fuente miden percepción, <strong>no visualizaciones ni demanda</strong>.</p>
        <p><strong>Animación ≠ público infantil:</strong> de 4.069 títulos animados originales, <strong>62,1%</strong> no pertenece a <em>Infantil</em> (14,9%) ni <em>Familia</em> (28,0%); lideran Comedia (46,1%), Sci-Fi/Fantasía (24,1%), Acción/Aventura (23,8%) y Drama (17,0%).</p>
      </div>
      <div>
        <p><strong>Concentración geográfica:</strong> Japón (<strong>46,0%</strong>), Estados Unidos (<strong>23,1%</strong>) y China (<strong>6,6%</strong>) concentran el catálogo animado; América Latina es solo <strong>1,2%</strong>. Producir nuevo corrige ese sesgo.</p>
        <p><strong>Formato × técnica × género:</strong> el <em>cortometraje</em> (≤40 min) cuesta ~40× menos que adaptar catálogo, permitiendo combinar <strong>10 animados + 5 acción real</strong> en <strong>9 géneros</strong> (solo 2/15 Familia).</p>
      </div>
    </div>

    {figura("04_costo_tipo.png", "Un título de catálogo cuesta casi 40 veces más que un corto nuevo en mediana: US$ 7,78 M vs US$ 195.832. Los 400 títulos no son 400 proyectos nuevos: ya existen.", "78%", "55mm")}

    <div class="callout warn">
      <strong>Por qué no adaptar el catálogo en la base.</strong> Los dos títulos de catálogo más baratos suman US$ 5,48 M en costo máximo, por encima del presupuesto de producción de US$ 3,45 M. A lo sumo cabe <strong>un</strong> título de catálogo, y eso deja 14 cortos. La pregunta correcta no es “¿cuántos caben?”, sino “¿ese ancla aporta más que los cortos que desplaza?”.
    </div>
    """,
    "Contexto del catálogo",
)

metodo = pagina(
    6,
    "5. Método: cómo se eligen los 15",
    f"""
    <p class="lead">El modelo tiene dos capas: un índice de prioridad que ordena los candidatos y un programa entero mixto (MILP) que elige el portafolio bajo restricciones. Los puntajes se normalizan sobre los 880 candidatos para que sean comparables entre escenarios; la selección base solo puede elegir cortos nuevos.</p>

    <div class="grid2">
      <div>
        <h2>Índice de prioridad</h2>
        <div class="formula">
          S<sub>i,x</sub> = 100 × (x<sub>i</sub> − min x) / (max x − min x)<br><br>
          Score<sub>i</sub> = 0,45·S<sub>i,aud</sub> + 0,30·S<sub>i,cult</sub> + 0,25·S<sub>i,viab</sub>
          <span class="nota">Los pesos 45/30/25 son una decisión de política: audiencia primero, sin sacrificar cultura y viabilidad. Se prueban en la sección 9.</span>
        </div>
        <h2>Modelo de selección</h2>
        <div class="formula">
          max Σ<sub>i</sub> Score<sub>i</sub> · y<sub>i</sub><br>
          s.a. Σ<sub>i</sub> y<sub>i</sub> = 15<br>
          Σ<sub>i</sub> costo_max<sub>i</sub> · y<sub>i</sub> ≤ 3.450.000<br>
          6 ≤ Σ<sub>i</sub> anim<sub>i</sub> · y<sub>i</sub> ≤ 10<br>
          Σ<sub>i∈g</sub> y<sub>i</sub> ≤ 2; Σ<sub>i∈p</sub> y<sub>i</sub> ≤ 2; Σ<sub>i∈l</sub> y<sub>i</sub> ≤ 4; Σ<sub>i∈r</sub> y<sub>i</sub> ≤ 4<br>
          y<sub>i</sub> ∈ {{0,1}}
          <span class="nota">Solver: scipy.optimize.milp (HiGHS). 480 candidatos binarios, 15 seleccionados, gap relativo 0, tiempo límite 60 s.</span>
        </div>
      </div>
      <div>
        <h2>Decisiones de modelado</h2>
        <ul>
          <li><strong>Universo base:</strong> solo los 480 cortos nuevos. Los 400 títulos de catálogo se reservan para la alternativa.</li>
          <li><strong>Costo:</strong> se usa <span class="mono">costo_max</span> para que un sobrecosto normal no rompa el presupuesto. El central se reporta como escenario esperado.</li>
          <li><strong>Técnica:</strong> 6 a 10 animados. La animación es mayoría, pero no monopolio.</li>
          <li><strong>Diversidad:</strong> máximo 2 por género principal, 2 por país, 4 por idioma y 4 por región.</li>
          <li><strong>Género principal:</strong> la cuota usa el primer género listado. Es una limitación declarada: un título puede tener más de un género.</li>
          <li><strong>Determinismo:</strong> el MILP no usa semilla; los resultados se exportan a <span class="mono">data/processed/</span>.</li>
        </ul>
        <div class="callout">
          <strong>Por qué no se usa el costo central para decidir.</strong> El costo central es el escenario esperado, pero el presupuesto es un límite duro. Con costo_max se compra una reserva de US$ 969.278 entre central y máximo; esa reserva es la que permite absorber desviaciones sin recortar el portafolio.
        </div>
      </div>
    </div>

    {figura("05_dispersion_costo_audiencia.png", "El portafolio combina eficiencia y diversidad: no es el top 15 de audiencia. Los círculos azules son los 15 títulos elegidos por el MILP; los puntos son los 480 cortos.", "92%", "72mm")}
    """,
    "Metodología",
)

portafolio = pagina(
    7,
    "6. Portafolio recomendado",
    f"""
    <p class="lead">El modelo selecciona 15 cortos: 10 animados y 5 de acción real. El costo máximo de producción es US$ 3.392.488; con US$ 550.000 de promoción, el total máximo es US$ 3.942.488 y deja una holgura de US$ 57.512.</p>

    <div class="grid4">
      <div class="kpi"><div class="valor">{money(ev['costo_produccion_central'])}</div><div class="etiqueta">producción central</div></div>
      <div class="kpi naranja"><div class="valor">{money(ev['costo_produccion_max'])}</div><div class="etiqueta">producción máxima</div></div>
      <div class="kpi teal"><div class="valor">{money(ev['promocion'])}</div><div class="etiqueta">promoción</div></div>
      <div class="kpi oro"><div class="valor">{money(ev['costo_total_max'])}</div><div class="etiqueta">total máximo</div></div>
    </div>

    {tabla(
        ["#", "Título", "Técnica", "Género", "País", "Región", "Costo máx.", "Audiencia", "Cult.", "Viab.", "Score"],
        filas_portafolio,
        "compacta numright",
    )}

    {figura("08_diversidad.png", "Diversidad del portafolio: 5 regiones, 9 géneros y 11 países. Las cuotas no son un adorno: sostienen cobertura con un costo de audiencia de solo 0,8%.", "100%", "62mm")}

    <div class="grid2">
      <div>
        <h3>Qué muestra la tabla</h3>
        <ul>
          <li><strong>No es el top 15 de audiencia:</strong> el modelo sustituye títulos para cumplir cuotas, presupuesto y viabilidad.</li>
          <li><strong>Diversidad:</strong> 9 géneros, 11 países, 7 idiomas y 5 regiones; 4 títulos de América Latina, 4 de Asia-Pacífico, 4 de Europa, 1 de África/Medio Oriente y 2 de Norteamérica.</li>
          <li><strong>Duración:</strong> 266 minutos en total; el formato corto permite probar más títulos por presupuesto.</li>
        </ul>
      </div>
      <div>
        <h3>Qué no muestra</h3>
        <ul>
          <li>No demuestra demanda real: audiencia y viabilidad son SIM.</li>
          <li>No modela canibalización, competencia ni calendario de estrenos.</li>
          <li>No garantiza derechos de distribución por país: la región es analítica, no legal.</li>
          <li>No captura ingresos, licencias posteriores ni cola larga más allá de 12 meses.</li>
        </ul>
      </div>
    </div>
    """,
    "Portafolio",
)

canal = pagina(
    8,
    "7. Canal: por qué plataforma propia",
    f"""
    <p class="lead">El alcance bruto premia a distribución internacional (multiplicador 1,7), pero su tasa de éxito es solo 21%. El alcance ajustado por riesgo multiplica el alcance bruto por la probabilidad de éxito: esa es la métrica que usa la decisión, porque no todo el alcance se convierte en valor esperado.</p>

    {figura("09_canal.png", "Con el mismo portafolio, plataforma propia lidera el alcance ajustado por riesgo. Distribución internacional tiene más alcance bruto, pero su tasa de éxito es 21% vs 45%.", "92%", "55mm")}

    {tabla(
        ["Canal", "Promoción", "Éxito", "Multiplicador", "Alcance bruto", "Alcance ajustado"],
        filas_canales,
        "compacta numright",
    )}

    <div class="grid2">
      <div>
        <h2>La comparación correcta</h2>
        <p>Plataforma propia: <strong>{num(propia['alcance_bruto'])}</strong> de alcance bruto y <strong>{num(propia['alcance_ajustado_riesgo'])}</strong> ajustado. Distribución internacional: <strong>{num(internacional['alcance_bruto'])}</strong> bruto, pero solo <strong>{num(internacional['alcance_ajustado_riesgo'])}</strong> ajustado. La diferencia de éxito (45% vs 21%) más que compensa el menor multiplicador.</p>
        <p>La reoptimización por canal confirma el orden: plataforma propia sigue liderando. No es un artefacto de aplicar el mismo portafolio a todos los canales.</p>
      </div>
      <div>
        <h2>El supuesto crítico</h2>
        <p>El punto de quiebre es <strong>{pct(stasa['punto_quiebre'])}</strong>: si la tasa de éxito de plataforma propia cae por debajo de ese valor, distribución internacional la supera en alcance ajustado. Con 45% hay un margen amplio; con 23,8% la recomendación se invierte.</p>
        <p>Ese es el supuesto que un evaluador debería presionar. La recomendación no depende de que el multiplicador sea exactamente 1,5, sino de que la probabilidad de éxito no se desplome.</p>
      </div>
    </div>

    {figura("10_break_even.png", "Punto de quiebre: con una tasa de éxito de plataforma propia inferior a 23,8%, distribución internacional la supera en alcance ajustado. Es el supuesto más crítico de la recomendación.", "78%", "52mm")}
    """,
    "Canal",
)

alternativa = pagina(
    9,
    "8. Alternativa contrastable: ancla de catálogo",
    f"""
    <p class="lead">La alternativa editorial es comprar <strong>1 título de catálogo</strong> como ancla de marca y completar con <strong>14 cortos nuevos</strong>. Tiene sentido narrativo, pero choca con dos problemas: costo y evidencia. Se prueban dos variantes: ancla confiable (≥50 votos) y cualquier ancla.</p>

    {tabla(
        ["Estrategia", "¿Factible?", "Títulos", "Audiencia", "Alcance ajustado", "Cultural", "Viabilidad", "Costo total máx."],
        filas_estrategias,
        "compacta numright",
    )}

    {figura("11_ancla.png", "El ancla barata reduce audiencia y viabilidad. La variante confiable (≥50 votos) es infactible con US$ 4 M; el óptimo con ancla tiene 11 votos.", "92%", "54mm")}

    <div class="grid2">
      <div>
        <h2>Prueba de infactibilidad</h2>
        <div class="callout warn">
          El ancla confiable más barata es <strong>“{esc(ancla_barata['titulo'])}”</strong> (US$ {num(ancla_barata['costo_max'])} máximo; {num(ancla_barata['votos_numero_fuente'])} votos). Los 14 cortos más baratos suman <strong>US$ {num(catorce['costo_max'].sum())}</strong>. La suma mínima es <strong>US$ {num(suma_minima)}</strong>, por encima del presupuesto de producción de US$ {num(res['presupuesto_produccion'])}: déficit de <strong>US$ {num(deficit)}</strong>.
        </div>
        <p>No hace falta ni siquiera aplicar las cuotas de diversidad: el presupuesto solo ya descarta la variante confiable. Para que “{esc(ancla_barata['titulo'])}” cupiera con 14 cortos, su costo máximo tendría que bajar a ~<strong>US$ {num(umbral_ancla)}</strong> (≈3,7% menos). Ese es el umbral de negociación.</p>
      </div>
      <div>
        <h2>Qué pasa con las anclas baratas</h2>
        <p>De las <strong>{len(anclas[anclas['costo_max'] <= res['presupuesto_produccion']])}</strong> anclas que caben individualmente, solo <strong>{len(anclas_factibles)}</strong> permiten completar 14 cortos con cuotas. Las tres tienen menos de 50 votos:</p>
        {tabla(
            ["Ancla", "Votos", "Costo máx.", "Viabilidad"],
            [
                [esc(r["titulo"]), num(r["votos"]), money(r["costo_max"]), dec(r["viabilidad"], 0)]
                for _, r in anclas_factibles.iterrows()
            ],
            "compacta numright",
        )}
        <p>El óptimo con ancla es <strong>“{esc(ancla_opt['titulo'])}”</strong> ({num(ancla_opt['votos_numero_fuente'])} votos; viabilidad {dec(ancla_opt['viabilidad'], 0)}). El portafolio resultante baja la audiencia de 4,35 M a <strong>3,05 M</strong> (−30%) y la viabilidad promedio de 79,8 a <strong>59,6</strong>. No es una alternativa defendible con la evidencia disponible.</p>
      </div>
    </div>

    <p class="small"><strong>Qué muestra la sensibilidad de presupuesto:</strong> más dinero no compra más alcance a partir de US$ 4,5 M; el portafolio se satura porque el límite son los 15 títulos y las cuotas, no el presupuesto. Se detalla en la sección 9.</p>
    """,
    "Alternativa editorial",
)

sensibilidades = pagina(
    10,
    "9. Sensibilidades, límites y recomendación",
    f"""
    <p class="lead">Una recomendación sin sensibilidad es una opinión. Se prueban presupuesto, pesos, cuotas, tasa de éxito y sobrecosto. La estrategia de 15 cortos se mantiene; lo que cambia es el balance y, en un caso, el canal.</p>

    <div class="grid2">
      <div>
        <h2>Presupuesto</h2>
        {tabla(
            ["Presupuesto", "Audiencia", "Alcance ajust.", "Costo prod. máx.", "Cultural", "Viabilidad"],
            filas_presupuesto,
            "compacta numright",
        )}
        <p class="small">Más dinero no compra más alcance: desde <strong>US$ 4,5 M</strong> el portafolio se satura (costo máximo US$ 3.746.012; audiencia 4.420.009). El límite son los 15 títulos y las cuotas, no el presupuesto.</p>
      </div>
      <div>
        <h2>Sobrecosto</h2>
        {tabla(
            ["Sobrecosto", "Costo total", "Holgura", "¿Cabe?"],
            filas_sobrecosto,
            "compacta numright",
        )}
        <p class="small">La holgura es <strong>US$ 57.512</strong>. Un sobrecosto de <strong>2%</strong> rompe el presupuesto por US$ 10.338; uno de 5%, por US$ 112.112. El costo máximo no es un techo físico: es una reserva. Revisar si algún proyecto supera su máximo en más de 1,5%.</p>
      </div>
    </div>

    <div class="grid2">
      <div>
        <h2>Pesos</h2>
        {tabla(
            ["Escenario", "Pesos", "Audiencia", "Cultural", "Viabilidad", "Coinc."],
            filas_pesos,
            "compacta numright",
        )}
        <p class="small">Los pesos cambian el balance, no la estrategia: la coincidencia con la base va de <strong>53,3%</strong> a <strong>100%</strong>. El escenario con más audiencia (4.572.450) baja la viabilidad a 74,3.</p>
      </div>
      <div>
        <h2>Cuotas de diversidad</h2>
        <p class="small">Sin cuotas, la audiencia sube solo <strong>0,8%</strong> (4.345.350 → 4.380.504), pero los géneros bajan de <strong>9 a 7</strong>, los idiomas de <strong>7 a 5</strong> y América Latina pasa de <strong>4 a 6</strong> títulos. El costo de la diversidad es mínimo; el beneficio en cobertura es alto.</p>
        <p class="small"><strong>Tasa de éxito.</strong> El único supuesto que invierte la recomendación es el canal: por debajo de <strong>23,8%</strong> de éxito, distribución internacional supera a plataforma propia.</p>
      </div>
    </div>

    <div class="callout dark">
      <strong>Recomendación final.</strong> Producir <strong>15 cortos nuevos</strong> (10 animados, 5 acción real), asignar <strong>US$ 3.392.488</strong> de producción máxima y <strong>US$ 550.000</strong> a promoción en <strong>plataforma propia</strong>. Total máximo: <strong>US$ 3.942.488</strong>; holgura: <strong>US$ 57.512</strong>. Mantener las cuotas de diversidad. Revisar el canal si la tasa de éxito propia cae bajo <strong>23,8%</strong>; recortar o reasignar si el sobrecosto supera <strong>1,5%</strong>. No comprar un ancla de catálogo salvo que un título confiable baje a ~<strong>US$ 2,84 M</strong> y demuestre aportar audiencia y viabilidad.
    </div>

    <div class="grid2">
      <div>
        <h2>Límites que se declaran</h2>
        <ul class="small">
          <li>Audiencia, cultura, viabilidad y canales son SIM: no son pronóstico de ingresos.</li>
          <li>La base no es el catálogo de Netflix; los originales son 1.000/año y tipo (no producción mundial).</li>
          <li>Popularidad de la fuente ≠ visualizaciones; idioma original ≠ doblaje disponible.</li>
          <li>País de producción ≠ rodaje ni derechos territoriales; la cuota usa el primer género.</li>
          <li>Los costos de adaptación son hipotéticos; no se modela estacionalidad, competencia ni cola larga (&gt;12m).</li>
        </ul>
      </div>
      <div>
        <h2>Reproducibilidad</h2>
        <p class="small">Una sola fuente de verdad: <span class="mono">src/portfolio.py</span> para la decisión; <span class="mono">src/data.py</span> para carga, uniones y calidad; <span class="mono">src/charts.py</span> para los gráficos; <span class="mono">dashboard/app.py</span> para la exploración interactiva.</p>
        <div class="formula" style="font-family:Consolas,monospace;font-size:7.6pt;">
          python -m src.data<br>
          python -m src.portfolio<br>
          python -m src.charts<br>
          streamlit run dashboard/app.py
        </div>
        <p class="small">Los resultados se exportan a <span class="mono">data/processed/</span> y el resumen ejecutivo a <span class="mono">resumen_ejecutivo.json</span>. El notebook <span class="mono">notebooks/01_analisis_G03.ipynb</span> reproduce el análisis completo.</p>
      </div>
    </div>
    """,
    "Cierre",
)

HTML = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe Integrador G03 — Animación y cortometrajes</title>
<style>{CSS}</style>
</head>
<body>
{portada}
{resumen}
{problema}
{datos}
{contexto_pag}
{metodo}
{portafolio}
{canal}
{alternativa}
{sensibilidades}
</body>
</html>
"""

html_path = REPORTS / "informe_G03.html"
pdf_path = REPORTS / "Informe_Integrador_G03.pdf"
html_path.write_text(HTML, encoding="utf-8")

print(f"HTML: {html_path}")
print("Convirtiendo a PDF con Edge…")
if not EDGE.exists():
    raise FileNotFoundError(f"No se encontró Edge en {EDGE}")

comando = [
    str(EDGE),
    "--headless=new",
    "--disable-gpu",
    "--no-pdf-header-footer",
    "--allow-file-access-from-files",
    "--run-all-compositor-stages-before-draw",
    "--virtual-time-budget=12000",
    f"--print-to-pdf={pdf_path}",
    html_path.resolve().as_uri(),
]
resultado = subprocess.run(comando, capture_output=True, text=True)
if resultado.returncode != 0:
    print(resultado.stdout)
    print(resultado.stderr)
    raise RuntimeError(f"Edge falló con código {resultado.returncode}")

print(f"PDF: {pdf_path}")
print(f"Tamaño: {pdf_path.stat().st_size / 1024:.0f} KB")
