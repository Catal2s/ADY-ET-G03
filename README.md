# G03 — Animación y cortometrajes
## Evaluación Final Transversal · ADY1104 Audiovisual 2.0

**Audiencia objetivo:** Dirección creativa / programación.  
**Decisión recomendada:** producir **15 cortos nuevos** —**10 animados y 5 de acción real**— y distribuirlos por **plataforma propia**.

| Métrica | Resultado |
|---|---|
| Costo de producción (máximo) | US$ 3.392.488 |
| Promoción | US$ 550.000 |
| Costo total máximo | US$ 3.942.488 |
| Holgura sobre US$ 4.000.000 | US$ 57.512 (1,5%) |
| Audiencia base (SIM) | 4.345.350 |
| Alcance bruto (SIM) | 6.518.025 |
| Alcance ajustado por riesgo (SIM) | 2.933.111 |
| Valor cultural promedio | 85,0 / 100 |
| Viabilidad promedio | 79,8 / 100 |
| Diversidad | 9 géneros · 11 países · 7 idiomas · 5 regiones |

> **Advertencia metodológica:** audiencia, valor cultural, viabilidad, costos de adaptación y canales son datos **SIM** del caso. No son observaciones históricas ni pronósticos de ingresos o taquilla. El catálogo original se usa como contexto, no como demanda futura.

---

## 1. Entregables

| Entregable | Archivo |
|---|---|
| Informe Integrador (10 páginas) | [`reports/Informe_Integrador_G03.pdf`](reports/Informe_Integrador_G03.pdf) |
| Presentación ejecutiva (8 diapositivas) | [`reports/Presentacion_Ejecutiva_G03.pptx`](reports/Presentacion_Ejecutiva_G03.pptx) |
| Dashboard interactivo (Streamlit) | [`dashboard/app.py`](dashboard/app.py) |
| Notebook reproducible | [`notebooks/01_analisis_G03.ipynb`](notebooks/01_analisis_G03.ipynb) |
| Guía de defensa | [`docs/GUIA_DEFENSA_G03.md`](docs/GUIA_DEFENSA_G03.md) |
| Código fuente | [`src/`](src/) |
| Datos y resultados procesados | [`data/`](data/) |

---

## 2. Estructura del repositorio

```text
ADY-ET/
├── data/
│   ├── *.csv                     # datos originales del caso y tablas puente
│   └── processed/                # resultados exportados por src/portfolio.py
├── docs/
│   ├── BRIEF_G03.pdf             # enunciado del caso
│   ├── GUIA_EFT_ESTUDIANTES.pdf  # guía del docente
│   └── GUIA_DEFENSA_G03.md       # preguntas, fórmulas y respuestas
├── notebooks/
│   └── 01_analisis_G03.ipynb     # análisis completo ejecutado
├── src/
│   ├── data.py                   # carga, uniones, calidad y contexto
│   ├── portfolio.py              # MILP, evaluación y escenarios
│   ├── charts.py                 # 16 gráficos del informe y notebook
│   ├── build_notebook.py         # genera el notebook
│   ├── build_report.py           # genera HTML → PDF con Edge
│   └── build_presentation.py     # genera el PPTX
├── dashboard/
│   └── app.py                    # dashboard Streamlit (6 pestañas)
├── images/                       # gráficos generados
├── reports/                      # PDF, PPTX y HTML del informe
├── requirements.txt
└── README.md
```

---

## 3. Datos y procedencia

| Archivo | Filas | Uso |
|---|---:|---|
| `catalogo_audiovisual_2_0.csv` | 32.471 | Catálogo común: 31.991 títulos originales + 480 cortos ficticios. Llave `contenido_id`. |
| `proyectos_animacion_cortos.csv` | 880 | Caso G03: 480 cortos nuevos + 400 títulos que ya existen en el catálogo. |
| `contenido_pais.csv` | — | Tabla puente título–país. Cobertura 93,0%. |
| `contenido_genero.csv` | — | Tabla puente título–género. Cobertura 96,7%. |
| `contenido_idioma.csv` | — | Tabla puente título–idioma. Cobertura 100%. |
| `canales_distribucion_escenario.csv` | 5 | Escenarios SIM de promoción, multiplicador y tasa de éxito. |
| `costos_series_estimados_SIM.csv` | 15.991 | Escenarios de costo de series; se carga como contexto, **no entra** en el modelo G03. |
| `dim_paises.csv`, `dim_idiomas.csv`, `DICCIONARIO_CAMPOS.csv` | — | Traducción, normalización y diccionario. |

### Decisiones de limpieza que cambian el resultado

1. **880 no son 880 proyectos nuevos.** Se separan los 480 cortos de los 400 títulos de catálogo. Mezclarlos invalidaría la comparación de costos.
2. **Faltante no es cero.** Hay 27.624 presupuestos y 26.826 recaudaciones nulas. No se imputan ceros.
3. **Años artificiales.** Hay exactamente 30 cortos por año entre 2010 y 2025; no se usa el año para inferir demanda.
4. **Costos incomparables.** Mediana de corto nuevo: US$ 195.832. Mediana de título de catálogo: US$ 7.776.002.
5. **Métricas SIM.** Audiencia, cultura, viabilidad y canales son escenarios, no historia.

---

## 4. Metodología resumida

### Índice de prioridad

Cada variable se normaliza a 0–100 sobre los 880 candidatos:

```text
S(i,x) = 100 · (x_i − mín x) / (máx x − mín x)

Score_i = 0,45 · S(i,audiencia) + 0,30 · S(i,cultural) + 0,25 · S(i,viabilidad)
```

Los pesos **45/30/25** son una decisión de política y se prueban en sensibilidad.

### Modelo de selección (MILP)

```text
máx  Σ Score_i · y_i
s.a. Σ y_i = 15
     Σ costo_max_i · y_i ≤ US$ 3.450.000
     6 ≤ Σ animación_i · y_i ≤ 10
     Σ y_i ≤ 2 por género principal
     Σ y_i ≤ 2 por país
     Σ y_i ≤ 4 por idioma
     Σ y_i ≤ 4 por región
     y_i ∈ {0,1}
```

- Solver: `scipy.optimize.milp` (HiGHS).
- Universo base: **480 cortos nuevos**. Los 400 títulos de catálogo se reservan para la estrategia alternativa.
- Costeo: `costo_max` (pesimista). El costo central se reporta como escenario esperado.
- Presupuesto de producción: US$ 4.000.000 − US$ 550.000 de promoción = **US$ 3.450.000**.

### Métricas

| Métrica | Definición |
|---|---|
| Audiencia base | Audiencia SIM esperada del título. |
| Alcance bruto | Audiencia base × multiplicador del canal. |
| Alcance ajustado por riesgo | Alcance bruto × tasa de éxito del canal. |
| Valor cultural | Índice SIM 0–100. |
| Viabilidad | Índice SIM 0–100. |
| Score | Combinación ponderada de los tres índices normalizados. |

---

## 5. Cómo reproducir

### Requisitos

```bash
python -m pip install -r requirements.txt
```

El informe usa **Microsoft Edge** en `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` para convertir HTML a PDF. Si Edge está en otra ruta, ajustar `EDGE` en `src/build_report.py`.

### Pipeline completo

```bash
# 1. Cargar datos, integrar candidatos y exportar tablas de contexto
python -m src.data

# 2. Resolver el MILP, evaluar escenarios y exportar resultados
python -m src.portfolio

# 3. Generar los 16 gráficos
python -m src.charts

# 4. Generar y ejecutar el notebook
python src/build_notebook.py
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_analisis_G03.ipynb

# 5. Generar informe PDF y presentación
python -m src.build_report
python -m src.build_presentation

# 6. Abrir el dashboard
streamlit run dashboard/app.py
```

En Windows, si la consola no muestra bien los acentos:

```bash
set PYTHONUTF8=1
```

---

## 6. Dashboard

Seis pestañas:

1. **Resumen** — KPIs, recomendación y semáforo de factibilidad.
2. **Contexto** — catálogo original, ratings, concentración geográfica.
3. **Candidatos** — exploración de los 880 registros y sus costos.
4. **Constructor** — selección manual con validación de presupuesto y cuotas.
5. **Escenarios** — canales, ancla de catálogo, sensibilidades.
6. **Método** — fórmulas, supuestos y límites.

```bash
streamlit run dashboard/app.py
```

---

## 7. Resultados de sensibilidad

| Escenario | Efecto |
|---|---|
| Sin cuotas de diversidad | Audiencia +0,8% (4.380.504), pero géneros 9→7 e idiomas 7→5. |
| Pesos con más audiencia | Audiencia 4.572.450, viabilidad 74,3; coincidencia 66,7% con la base. |
| Pesos con más cultura | Cultural 90,3; audiencia 4.016.091. |
| Presupuesto US$ 3,0 M | Audiencia 4.282.219; el portafolio se ajusta, no desaparece. |
| Presupuesto ≥ US$ 4,5 M | Se satura: el límite son los 15 títulos y las cuotas, no el dinero. |
| Sobrecosto 1,5% | Aún cabe: holgura US$ 6.625. |
| Sobrecosto 2,0% | Rompe el presupuesto por US$ 10.338. |
| Tasa de éxito propia < 23,8% | Distribución internacional supera en alcance ajustado. |
| Ancla confiable (≥50 votos) | **Infactible**: déficit mínimo US$ 107.787. |
| Ancla óptima (`The Island of Siliang`, 11 votos) | Audiencia 3.050.319 (−30%), viabilidad 59,6. |

---

## 8. Límites declarados

- Audiencia, cultura, viabilidad, costos de adaptación y canales son **SIM**.
- La base **no es el catálogo de Netflix**; los originales están muestreados a **1.000 títulos por año y tipo** (no representan la producción mundial absoluta).
- **Animación ≠ público infantil**: en el catálogo original, 62,1% de la animación no es *Infantil* (14,9%) ni *Familia* (28,0%).
- **Idioma original ≠ doblaje disponible**; **país de producción ≠ rodaje ni derechos de distribución**; **popularidad de la fuente ≠ visualizaciones reales**.
- La cuota de género usa el **primer género listado**.
- No se modelan estacionalidad, competencia, canibalización ni cola larga.
- El horizonte es de 12 meses; no captura licencias posteriores.

---

## 9. Equipo

- **Integrantes:** Javier Cataldo y Martin Papic
- **Curso:** ADY1104 Audiovisual 2.0
- **Entrega:** miércoles 2 de diciembre de 2026, 23:59
- **Defensa:** jueves 3 de diciembre de 2026

---

## 10. Nota de honestidad intelectual

Este trabajo distingue explícitamente:

| Tipo | Ejemplo |
|---|---|
| **Dato original** | `contenido_id`, títulos, países, géneros, idiomas, votos. |
| **Dato transformado** | Primer género, región analítica, normalización 0–100. |
| **Estimación** | Costo máximo, score, tasas de éxito. |
| **Escenario simulado** | Canales, ancla de catálogo, sensibilidades. |

La recomendación se sostiene en la lógica de decisión y en la comparación de alternativas, no en la precisión de los valores SIM.
