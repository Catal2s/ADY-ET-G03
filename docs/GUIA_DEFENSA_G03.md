# Guía de defensa — Caso G03

**Animación y cortometrajes · ADY1104 Audiovisual 2.0 · EFT**
Documento de apoyo para exponer y responder preguntas. No reemplaza al informe: lo traduce a argumentos.

---

## 1. Pitch de 60 segundos

> Tenemos US$ 4 millones para un ciclo de 12 meses. El archivo G03 trae 880 registros, pero no son 880 proyectos nuevos: son 480 cortos ficticios más 400 títulos que ya existen en el catálogo. Decidimos producir **15 cortos nuevos**, **10 animados y 5 de acción real**, costeados con el escenario pesimista. El portafolio cuesta **US$ 3.942.488** con promoción, deja **US$ 57.512** de holgura y proyecta **2.933.111** de alcance ajustado por riesgo. Lo distribuimos por **plataforma propia**, porque aunque distribución internacional tiene más alcance bruto, su tasa de éxito es 21% frente a 45%. La alternativa de comprar un título de catálogo como ancla no es defendible: el ancla confiable más barata ya rompe el presupuesto. Y las cuotas de diversidad cuestan solo 0,8% de audiencia, pero evitan concentrar el portafolio.

---

## 2. La decisión en una tabla

| Elemento | Decisión | Por qué |
|---|---|---|
| Qué producir | 15 cortos nuevos | Dato del caso: 15 títulos. |
| Mezcla | 10 animados + 5 acción real | Cumple 6–10 animados y evita monopolio de técnica. |
| Costeo | `costo_max` | El presupuesto es límite duro; el costo es incierto. |
| Diversidad | 9 géneros, 11 países, 7 idiomas, 5 regiones | Evita concentración y mejora cobertura. |
| Canal | Plataforma propia | Mayor alcance ajustado por riesgo y menor costo por mil. |
| Promoción | US$ 550.000 | Dato SIM del canal. |
| Costo total máximo | US$ 3.942.488 | Producción máxima + promoción. |
| Holgura | US$ 57.512 (1,5%) | Reserva para sobrecosto. |
| Ancla de catálogo | No | Infactible con evidencia confiable y destruye audiencia/viabilidad. |

---

## 3. Guion de exposición (6–7 minutos)

### Diapositiva 1 — Portada (30 s)
- Saludo y contexto: unidad de contenidos, US$ 4 M, 12 meses, caso G03.
- Decir la recomendación completa de entrada.
- Aclarar que las métricas son SIM.

### Diapositiva 2 — Problema (45 s)
- No se pueden financiar 880 registros.
- Tres decisiones: qué producir, cómo diversificar, por qué canal.
- Restricciones: presupuesto duro, 15 títulos, 6–10 animados, cuotas, incertidumbre.

### Diapositiva 3 — Datos (60 s)
- 32.471 filas de catálogo; 880 del caso; 480 cortos + 400 títulos existentes.
- Cinco trampas: duplicación conceptual, años artificiales, costos incomparables, faltantes y SIM.
- Decisión: no imputar ceros y separar las dos líneas.

### Diapositiva 4 — Método (60 s)
- Índice 0–100 con pesos 45/30/25.
- MILP: 15 títulos, presupuesto, mezcla y cuotas.
- Costo máximo, no central.
- Solver HiGHS, 480 binarias, determinista.

### Diapositiva 5 — Portafolio (60 s)
- 15 títulos, 10/5.
- Costo máximo, promoción y holgura.
- Diversidad resultante.
- “No es el top 15 de audiencia”.

### Diapositiva 6 — Canal (60 s)
- Propia: 6,52 M bruto, 2,93 M ajustado.
- Internacional: 7,39 M bruto, 1,55 M ajustado.
- Quiebre en 23,8%.
- Reoptimización confirma el orden.

### Diapositiva 7 — Alternativa y sensibilidad (60 s)
- Ancla confiable infactible: déficit US$ 107.787.
- Solo 3 anclas permiten 14 cortos, todas con <50 votos.
- Pesos cambian el balance, no la estrategia.
- Sin cuotas: +0,8% audiencia, pero se pierden 2 géneros y 2 idiomas.

### Diapositiva 8 — Cierre (30 s)
- Repetir la decisión.
- Disparadores: éxito <23,8%, sobrecosto >1,5%, ancla <US$ 2,84 M.
- Cerrar con la lógica, no con los números SIM.

---

## 4. Procedencia y auditoría de datos

### 4.1 Qué es dato original, transformado, estimado y simulado

| Tipo | Ejemplos | Uso |
|---|---|---|
| **Original** | `contenido_id`, títulos, países, géneros, idiomas, votos, ratings. | Base de la auditoría y del contexto. |
| **Transformado** | Primer género, región analítica, normalización 0–100, traducciones. | Operacionaliza cuotas y scores. |
| **Estimado** | `costo_min`, `costo_central`, `costo_max`, audiencia, cultura, viabilidad. | Insumos del modelo; se declaran como SIM/estimados. |
| **Simulado** | Los 5 canales, la estrategia con ancla, las sensibilidades. | Comparación de alternativas. |

### 4.2 Los archivos y su función

| Archivo | Filas | Función |
|---|---:|---|
| `catalogo_audiovisual_2_0.csv` | 32.471 | Catálogo común. 31.991 originales + 480 cortos ficticios. |
| `proyectos_animacion_cortos.csv` | 880 | Caso G03: 480 cortos nuevos + 400 títulos del catálogo. |
| `contenido_pais.csv` | — | Puente título–país. Cobertura 93,0%. |
| `contenido_genero.csv` | — | Puente título–género. Cobertura 96,7%. |
| `contenido_idioma.csv` | — | Puente título–idioma. Cobertura 100%. |
| `canales_distribucion_escenario.csv` | 5 | Canales SIM con promoción, multiplicador y éxito. |
| `costos_series_estimados_SIM.csv` | 15.991 | Costos de series; contexto, **no** entra en G03. |
| `dim_paises.csv`, `dim_idiomas.csv`, `DICCIONARIO_CAMPOS.csv` | — | Traducción y diccionario. |

### 4.3 Llave, duplicados y uniones

- **Llave primaria:** `contenido_id`. Se verificó que hay 32.471 IDs únicos en el catálogo: no hay duplicados por ID.
- **Uniones:** los puentes pueden tener varias filas por título (un título puede tener varios países, géneros o idiomas). Por eso se agrega con `groupby` y listas, no con un `merge` ingenuo que multiplicaría filas.
- **Riesgo evitado:** si se hiciera `merge` directo con las tres tablas puente, un título con 3 géneros y 2 países generaría 6 filas y duplicaría su costo y audiencia. Eso se controla agregando antes de unir.
- **Cobertura:** se declara la cobertura de cada puente; no se inventan países, géneros ni idiomas faltantes.
- **Región:** se construye a partir de una tabla de traducción y agrupación analítica. No es una región legal ni de derechos.

### 4.4 Las cinco trampas

1. **880 ≠ 880 proyectos nuevos.** 480 cortos + 400 títulos que ya existen. Se separan las estrategias.
2. **Años artificiales.** Exactamente 30 cortos por año entre 2010 y 2025. No se puede inferir tendencia real.
3. **Costos incomparables.** Mediana de corto US$ 195.832; mediana de catálogo US$ 7.776.002.
4. **Faltante ≠ cero.** 27.624 presupuestos y 26.826 recaudaciones nulas. Imputar 0 habría creado falsos ceros.
5. **Métricas SIM.** Audiencia, cultura, viabilidad, costos de adaptación y canales no son observaciones históricas.

### 4.5 Frase para defender la limpieza

> “No limpiamos para que los números se vean bonitos; limpiamos para que la comparación sea válida. Si mezclo un corto de US$ 200.000 con una adaptación de US$ 8 millones, el presupuesto se agota con dos títulos y la conclusión deja de ser sobre cortometrajes.”

---

## 5. Método: fórmulas y por qué

### 5.1 Normalización

Cada variable se normaliza a 0–100 sobre los **880 candidatos**:

```text
S(i,x) = 100 · (x_i − mín x) / (máx x − mín x)
```

**Por qué sobre 880 y no sobre los 15 elegidos:** si se normalizara sobre la selección, cada escenario tendría una escala distinta y los scores no serían comparables. Sobre 880, un score de 90 significa lo mismo en la base, en el ancla y en las sensibilidades.

### 5.2 Score

```text
Score_i = 0,45 · S(i,audiencia) + 0,30 · S(i,cultural) + 0,25 · S(i,viabilidad)
```

**Por qué 45/30/25:** es una decisión de política. Audiencia primero porque el negocio necesita alcance; cultura y viabilidad como contrapesos. No es una verdad revelada: se prueba en sensibilidad y la estrategia no cambia.

### 5.3 Modelo de selección

```text
máx  Σ Score_i · y_i
s.a. Σ y_i = 15
     Σ costo_max_i · y_i ≤ 3.450.000
     6 ≤ Σ animación_i · y_i ≤ 10
     Σ_{i∈g} y_i ≤ 2   para cada género principal g
     Σ_{i∈p} y_i ≤ 2   para cada país p
     Σ_{i∈l} y_i ≤ 4   para cada idioma l
     Σ_{i∈r} y_i ≤ 4   para cada región r
     y_i ∈ {0,1}
```

- **Solver:** `scipy.optimize.milp` con HiGHS.
- **Tamaño:** 480 variables binarias en la base.
- **Determinismo:** no usa semilla; el resultado es reproducible.
- **Presupuesto de producción:** US$ 4.000.000 − US$ 550.000 = **US$ 3.450.000**.

### 5.4 Por qué costo máximo

El costo central es el escenario esperado; el máximo es el pesimista. Si se decide con el central, cualquier desviación normal rompe el presupuesto. Con `costo_max` se compra una reserva de **US$ 969.278** entre central y máximo. Esa reserva es la que permite absorber sobrecostos sin recortar el portafolio.

### 5.5 Métricas

| Métrica | Fórmula | Lectura |
|---|---|---|
| Audiencia base | Σ audiencia SIM | Tamaño esperado del portafolio. |
| Alcance bruto | Audiencia × multiplicador del canal | Exposición potencial. |
| Alcance ajustado | Alcance bruto × tasa de éxito | Valor esperado; métrica de decisión. |
| Costo por mil ajustado | Costo total máximo / (alcance ajustado / 1.000) | Eficiencia del canal. |
| Valor cultural | Promedio del índice 0–100 | Impacto cultural. |
| Viabilidad | Promedio del índice 0–100 | Facilidad de ejecución. |
| Índice de diversidad regional | 1 − Σ p_r² (Simpson) | 0 = una región; más alto = más diverso. |

---

## 6. Resultados que hay que saber de memoria

| Dato | Valor |
|---|---|
| Títulos | 15 |
| Animación / acción real | 10 / 5 |
| Producción central | US$ 2.423.210 |
| Producción mínima | US$ 1.817.402 |
| Producción máxima | US$ 3.392.488 |
| Promoción | US$ 550.000 |
| Costo total máximo | US$ 3.942.488 |
| Holgura | US$ 57.512 |
| Audiencia base | 4.345.350 |
| Alcance bruto | 6.518.025 |
| Alcance ajustado | 2.933.111 |
| Cultural promedio | 85,0 |
| Viabilidad promedio | 79,8 |
| Score promedio | 85,55 |
| Duración total | 266 minutos |
| Diversidad | 9 géneros / 11 países / 7 idiomas / 5 regiones |
| Regiones | LATAM 4 · Asia-Pacífico 4 · Europa 4 · África 1 · Norteamérica 2 |
| Índice de diversidad regional | 0,764 |

### Canales con el mismo portafolio

| Canal | Promoción | Éxito | Mult. | Bruto | Ajustado | Costo/1.000 ajustado |
|---|---:|---:|---:|---:|---:|---:|
| **Plataforma propia** | US$ 550.000 | 45% | 1,5 | 6.518.025 | **2.933.111** | **US$ 1.344** |
| Festivales regionales | US$ 250.000 | 36% | 1,1 | 4.779.885 | 1.720.759 | US$ 2.117 |
| Distribución internacional | US$ 600.000 | 21% | 1,7 | 7.387.095 | 1.551.290 | US$ 2.574 |
| Programación educativa | US$ 400.000 | 25% | 1,3 | 5.648.955 | 1.412.239 | US$ 2.685 |
| Contenido de marca | US$ 350.000 | 29% | 1,0 | 4.345.350 | 1.260.152 | US$ 2.970 |

**Argumento clave:** internacional tiene más alcance bruto, pero es el segundo peor en costo por mil ajustado. No se elige por exposición; se elige por valor esperado.

---

## 7. Punto de quiebre del canal

La recomendación depende de la tasa de éxito de plataforma propia. Igualamos el alcance ajustado de propia y de internacional:

```text
Audiencia × 1,5 × s = Audiencia × 1,7 × 0,21
1,5 · s = 0,357
s = 0,238 → 23,8%
```

**Interpretación:** si la tasa de éxito de propia cae por debajo de 23,8%, internacional la supera. Con 45% hay un margen de 21,2 puntos porcentuales. Ese es el supuesto que un evaluador debería presionar.

**Pregunta trampa:** “¿Y si el multiplicador de propia no es 1,5?”
**Respuesta:** el orden no depende solo del multiplicador. Para que internacional gane con 21% de éxito, propia necesitaría un multiplicador menor a 0,357/0,45 = **0,79**, es decir, menos de 0,79× la audiencia base. Eso es implausible. El supuesto crítico es la tasa de éxito, no el multiplicador.

---

## 8. Alternativa del ancla de catálogo

### 8.1 Qué se probó

Comprar **1 título de catálogo** como ancla de marca y completar con **14 cortos nuevos**. Se probaron dos variantes:

| Variante | Resultado |
|---|---|
| Ancla confiable (≥50 votos) | **Infactible**. |
| Cualquier ancla (sin umbral de votos) | Factible, pero con 11 votos y viabilidad 59,6. |

### 8.2 Prueba de infactibilidad

- Ancla confiable más barata: **`Missing Link`**, costo máximo **US$ 2.952.070**, 860 votos.
- Los 14 cortos más baratos suman **US$ 605.717**.
- Suma mínima: **US$ 3.557.787**.
- Presupuesto de producción: **US$ 3.450.000**.
- **Déficit: US$ 107.787.**

No hace falta aplicar cuotas de diversidad: el presupuesto solo ya la descarta.

### 8.3 Umbral de negociación

Para que `Missing Link` cupiera con 14 cortos, su costo máximo tendría que bajar a:

```text
3.450.000 − 605.717 = 2.844.283
```

Es decir, **~3,7% menos** que su costo máximo actual. Ese es el precio al que la conversación cambiaría.

### 8.4 Cuántas anclas caben

- **10** anclas caben individualmente en el presupuesto de producción.
- Solo **3** permiten completar 14 cortos con cuotas:
  - `The Island of Siliang` — 11 votos — US$ 2.727.102 — viabilidad 32.
  - `Chained Soldier` — 37 votos — US$ 2.756.570 — viabilidad 41.
  - `The World of Fantasy` — 2 votos — US$ 2.764.823 — viabilidad 62.
- **Ninguna tiene ≥50 votos.** No hay evidencia suficiente para defenderlas.

### 8.5 Costo de elegir el ancla óptima

| Métrica | 15 cortos | Ancla + 14 cortos | Cambio |
|---|---:|---:|---:|
| Audiencia | 4.345.350 | 3.050.319 | −29,8% |
| Alcance ajustado | 2.933.111 | 2.058.965 | −29,8% |
| Cultural | 85,0 | 74,0 | −11,0 |
| Viabilidad | 79,8 | 59,6 | −20,2 |
| Costo total máximo | US$ 3.942.488 | US$ 3.994.950 | +US$ 52.462 |
| Títulos | 15 | 15 | — |

**Conclusión:** el ancla no compra audiencia ni viabilidad; compra marca a un costo alto y con evidencia débil.

---

## 9. Sensibilidades

### 9.1 Presupuesto

| Presupuesto total | Audiencia | Alcance ajustado | Producción máxima | Cultural | Viabilidad |
|---:|---:|---:|---:|---:|---:|
| US$ 3,0 M | 4.282.219 | 2.890.498 | US$ 2.395.579 | 86,7 | 75,7 |
| US$ 3,5 M | 4.338.926 | 2.928.775 | US$ 2.896.198 | 87,9 | 74,1 |
| **US$ 4,0 M** | **4.345.350** | **2.933.111** | **US$ 3.392.488** | **85,0** | **79,8** |
| US$ 4,5 M | 4.420.009 | 2.983.506 | US$ 3.746.012 | 86,4 | 75,3 |
| US$ 5,0 M | 4.420.009 | 2.983.506 | US$ 3.746.012 | 86,4 | 75,3 |

**Lectura:** más dinero no compra más alcance a partir de US$ 4,5 M. El límite son los 15 títulos y las cuotas, no el presupuesto. A US$ 3,0 M el portafolio se ajusta, no desaparece.

### 9.2 Pesos

| Escenario | Pesos | Audiencia | Cultural | Viabilidad | Coincidencia con base |
|---|---|---:|---:|---:|---:|
| Base | 45/30/25 | 4.345.350 | 85,0 | 79,8 | 100,0% |
| Audiencia | 60/20/20 | 4.572.450 | 82,4 | 74,3 | 66,7% |
| Cultura | 20/55/25 | 4.016.091 | 90,3 | 76,4 | 73,3% |
| Viabilidad | 20/25/55 | 3.889.359 | 79,9 | 89,9 | 53,3% |
| Equilibrado | 1/3 cada uno | 4.271.575 | 85,8 | 80,3 | 86,7% |

**Lectura:** los pesos cambian el balance, no la estrategia de 15 cortos. La coincidencia va de 53,3% a 100%.

### 9.3 Cuotas de diversidad

| Métrica | Con cuotas | Sin cuotas |
|---|---:|---:|
| Audiencia | 4.345.350 | 4.380.504 (+0,8%) |
| Géneros | 9 | 7 |
| Idiomas | 7 | 5 |
| Títulos LATAM | 4 | 6 |

**Lectura:** la diversidad cuesta 0,8% de audiencia y gana 2 géneros y 2 idiomas. Es una decisión de política, no un error de optimización.

### 9.4 Sobrecosto

| Sobrecosto | Costo total | Holgura | ¿Cabe? |
|---:|---:|---:|---|
| 0,0% | US$ 3.942.488 | US$ 57.512 | Sí |
| 1,0% | US$ 3.976.413 | US$ 23.587 | Sí |
| 1,5% | US$ 3.993.375 | US$ 6.625 | Sí |
| 2,0% | US$ 4.010.338 | −US$ 10.338 | **No** |
| 5,0% | US$ 4.112.112 | −US$ 112.112 | **No** |
| 10,0% | US$ 4.281.737 | −US$ 281.737 | **No** |

**Lectura:** la holgura es de 1,5%. Un sobrecosto de 2% rompe el presupuesto. Por eso se monitorea el costo por título y se activa revisión si algún proyecto supera su máximo en más de 1,5%.

### 9.5 Tasa de éxito

La tabla completa está en `data/processed/sensibilidad_tasa_exito.csv`. El punto de quiebre es **23,8%**. Por debajo, distribución internacional supera a plataforma propia.

---

## 10. Preguntas probables y respuestas cortas

### Sobre los datos

**1. ¿Por qué dicen que 880 no son 880 proyectos nuevos?**
Porque el archivo G03 combina 480 cortos ficticios con 400 títulos que ya existen en el catálogo. Si se suman como si fueran nuevos, se duplica el catálogo y se comparan costos de proyectos nuevos con costos de adaptación.

**2. ¿Cómo lo verificaron?**
Por `contenido_id`: los 400 títulos del archivo G03 ya están en el catálogo común. El catálogo tiene 32.471 IDs únicos = 31.991 originales + 480 cortos.

**3. ¿Qué hicieron con los nulos?**
Se trataron como “sin dato”, no como cero. Imputar 0 en presupuesto o recaudación habría creado falsos ceros y sesgado cualquier cálculo financiero.

**4. ¿Por qué no usaron la recaudación?**
Porque tiene 26.826 nulos y no es comparable entre títulos de distintas épocas y mercados. Además, el caso no pide pronosticar taquilla; pide seleccionar un portafolio.

**5. ¿Por qué el rating no es demanda?**
Porque mide calidad percibida por usuarios de la fuente, no visualizaciones ni ingresos. Se usa como contexto de calidad, no como predictor.

**6. ¿Cómo unieron las tablas puente?**
Agregando primero por `contenido_id` y luego uniendo. Un `merge` directo con tres tablas de muchos-a-muchos multiplicaría filas y duplicaría costos y audiencias.

**7. ¿Qué cobertura tienen los puentes?**
Género 96,7%, país 93,0%, idioma 100%. Se declara; no se inventan datos faltantes.

**8. ¿Los años de los cortos son reales?**
No. Hay exactamente 30 por año entre 2010 y 2025. Es una estructura artificial; no se usa para inferir tendencia.

**9. ¿Por qué la región es analítica y no legal?**
Porque el país de producción no equivale a derechos de distribución. La región sirve para medir diversidad, no para autorizar licencias.

**10. ¿El catálogo es una muestra representativa del mundo?**
No. Es un catálogo curado, con sesgo hacia Japón, Estados Unidos y China. Se usa como contexto, no como población estadística.

### Sobre el método

**11. ¿Por qué MILP y no un ranking?**
Porque un ranking no garantiza 15 títulos, presupuesto, mezcla de técnica y cuotas al mismo tiempo. El MILP elige la mejor combinación factible, no los 15 mejores individuales.

**12. ¿Por qué 45/30/25?**
Es una decisión de política: audiencia primero, con cultura y viabilidad como contrapesos. Se prueba en sensibilidad y la estrategia se mantiene.

**13. ¿Por qué normalizar sobre 880 y no sobre los 15?**
Para que los scores sean comparables entre escenarios. Si se normalizara sobre cada selección, un 90 en la base no significaría lo mismo que un 90 en el ancla.

**14. ¿Por qué costo máximo?**
Porque el presupuesto es un límite duro y el costo es incierto. Con el central, cualquier desviación normal rompe el presupuesto. El máximo compra una reserva de US$ 969.278.

**15. ¿Por qué 10 animados y no 6 o 15?**
El brief fija 15 proyectos y US$ 4 M, pero **el rango 6–10 animados es una restricción editorial definida por el equipo** (no una regla del brief). Se fijó 6–10 para dar mayoría a la animación —respaldada por su mejor rating mediano en el catálogo— sin volver el portafolio monopólico en una sola técnica. Dentro de ese rango, el MILP eligió 10 animados y 5 de acción real como la combinación óptima factible.

**16. ¿Por qué no 15 animados?**
Porque el equipo fijó un tope editorial de 10 animados para evitar concentrar riesgo creativo y de producción en una sola técnica, manteniendo 5 cortos de acción real para equilibrar el portafolio (formato × técnica × género).

**16b. ¿No es la animación solo para público infantil?**
No — y el brief lo advierte explícitamente. En el catálogo original hay 4.069 títulos animados: solo **14,9% (608)** tiene el género *Infantil (Kids)* y **28,0% (1.140)** tiene *Familia*. El **62,1% (2.527)** no pertenece ni a *Kids* ni a *Familia*; dominan *Comedia* (46,1%), *Sci-Fi y fantasía* (24,1%), *Acción y aventura* (23,8%) y *Drama* (17,0%). En nuestro portafolio de 15 cortos ocurre lo mismo: cubre 9 géneros (Documental, Ciencia ficción, Terror, Misterio, Drama, Comedia, Aventura, Fantasía y solo 2/15 Familia).

**16c. ¿Quién es la audiencia objetivo y qué reglas de interpretación aplicaron?**
La audiencia es **Dirección creativa / programación**, que debe aprobar el portafolio de 15 títulos y su canal de promoción. Aplicamos todas las reglas de la guía EFT: la base **no es el catálogo de Netflix**, los originales están muestreados a **1.000 títulos por año y tipo** (no se infiere producción mundial por año), **idioma original ≠ doblaje disponible**, **país de producción ≠ rodaje ni derechos territoriales**, **popularidad fuente ≠ visualizaciones reales** y los nulos financieros no equivalen a cero.

**17. ¿Cómo usan el primer género?**
La cuota de género usa el primer género listado. Es una limitación declarada: un título puede tener más de un género. Se eligió por simplicidad y reproducibilidad.

**18. ¿El modelo es determinista?**
Sí. No usa semilla. HiGHS resuelve el mismo MILP y produce el mismo resultado. Los outputs se exportan a `data/processed/`.

**19. ¿Qué pasa si cambio el presupuesto a US$ 3 M?**
El portafolio se ajusta: audiencia 4.282.219, alcance ajustado 2.890.498. No desaparece; cambia la mezcla.

**20. ¿Qué pasa si subo el presupuesto a US$ 5 M?**
Se satura en US$ 3.746.012 de producción y 4.420.009 de audiencia. El límite son los 15 títulos y las cuotas, no el dinero.

### Sobre la recomendación

**21. ¿Por qué plataforma propia si internacional tiene más alcance bruto?**
Porque la decisión usa alcance ajustado por riesgo. Propia: 6,52 M × 45% = 2,93 M. Internacional: 7,39 M × 21% = 1,55 M. Además, propia tiene el menor costo por mil ajustado (US$ 1.344 vs US$ 2.574).

**22. ¿Qué tendría que pasar para cambiar de canal?**
Que la tasa de éxito de propia caiga bajo 23,8%. Con 45% hay 21,2 puntos de margen.

**23. ¿Y si el multiplicador de propia es menor?**
Para que internacional gane, propia necesitaría un multiplicador menor a 0,79. Es implausible. El supuesto crítico es la tasa de éxito.

**24. ¿Por qué no comprar un ancla de catálogo?**
Porque el ancla confiable más barata (`Missing Link`, 860 votos) más los 14 cortos más baratos suman US$ 3.557.787, con déficit de US$ 107.787. No hay presupuesto.

**25. ¿Y con un ancla barata de pocos votos?**
Solo 3 anclas permiten completar 14 cortos con cuotas, y las tres tienen menos de 50 votos. La mejor baja la audiencia 30% y la viabilidad a 59,6. No es defendible.

**26. ¿Cuántas anclas caben individualmente?**
10 caben en el presupuesto de producción, pero solo 3 permiten completar el portafolio con cuotas. Ninguna es confiable.

**27. ¿A qué precio cambiaría la recomendación del ancla?**
Si `Missing Link` bajara a ~US$ 2,84 M (≈3,7% menos), cabría con 14 cortos. Ese es el umbral de negociación.

**28. ¿Las cuotas de diversidad son un capricho?**
No. Cuestan 0,8% de audiencia y evitan concentrar 6 de 15 títulos en América Latina. Sin cuotas, los géneros bajan de 9 a 7 y los idiomas de 7 a 5.

**29. ¿Qué pasa si hay sobrecosto?**
Con 1,5% aún cabe (holgura US$ 6.625). Con 2% se rompe por US$ 10.338. Por eso se monitorea y se revisa si un proyecto supera su máximo en más de 1,5%.

**30. ¿La recomendación depende de los pesos?**
No. Con pesos de audiencia, cultura, viabilidad o equilibrio, la estrategia de 15 cortos se mantiene; cambia el balance. La coincidencia va de 53,3% a 100%.

### Sobre las limitaciones

**31. ¿Cuál es la principal debilidad del trabajo?**
Que audiencia, cultura, viabilidad y canales son SIM. No son observaciones históricas ni pronóstico de ingresos. El valor está en la lógica de decisión y en la comparación de alternativas, no en la precisión de esos valores.

**32. ¿Qué no modelaron?**
Estacionalidad, competencia, canibalización, derechos por país, cola larga, licencias posteriores y calendario de estrenos.

**33. ¿Por qué no calcularon ROI?**
Porque el caso no entrega ingresos ni precios de licencia. Calcular ROI habría exigido inventar una tasa de retorno, lo que habría hecho el resultado más frágil, no más completo.

**34. ¿Por qué el informe tiene 10 páginas?**
Porque la guía pide 6–10 y se priorizó claridad: una sección por página, con tablas y gráficos que se pueden defender.

**35. ¿Cómo se reproduce?**
Con `python -m src.data`, `python -m src.portfolio`, `python -m src.charts`, el notebook y `streamlit run dashboard/app.py`. Todo está en el README.

**36. ¿Qué aporta el dashboard?**
Permite explorar los 880 candidatos, construir un portafolio manual con validación de presupuesto y cuotas, comparar canales y ver sensibilidades. No es un adorno: es la herramienta para responder “¿y si cambiamos esto?”.

---

## 11. Errores que NO se deben cometer en la defensa

1. **Decir “los datos son reales”.** Son SIM. Decirlo con naturalidad y explicar qué sí es original.
2. **Decir “elegimos los 15 mejores”.** No es un ranking; es un portafolio con restricciones.
3. **Decir “el ancla es imposible”.** Es infactible **con evidencia confiable**; con anclas de pocos votos es factible pero no defendible.
4. **Decir “internacional tiene menos alcance”.** Tiene más alcance bruto; pierde en ajustado por riesgo.
5. **Decir “la diversidad es gratis”.** Cuesta 0,8% de audiencia; es un trade-off explícito.
6. **Decir “el costo máximo es el costo real”.** Es un escenario pesimista; el central es US$ 2,42 M.
7. **Inventar un ROI.** No hay ingresos en el caso. Mejor decir que no se calculó y por qué.
8. **Confundir país de producción con derechos.** La región es analítica, no legal.
9. **Presentar los 880 como 880 proyectos nuevos.** Es el error más grave y el más fácil de detectar.
10. **Leer las diapositivas.** La presentación es un apoyo; la explicación debe salir del dominio del tema.

---

## 12. Glosario mínimo

| Término | Significado |
|---|---|
| **SIM** | Dato simulado del caso; no es observación histórica. |
| **MILP** | Programa lineal entero mixto; optimización con variables binarias. |
| **HiGHS** | Solver usado por `scipy.optimize.milp`. |
| **Score** | Índice ponderado 0–100 que ordena candidatos. |
| **Alcance bruto** | Audiencia × multiplicador del canal. |
| **Alcance ajustado** | Alcance bruto × tasa de éxito; valor esperado. |
| **Holgura** | Diferencia entre presupuesto y costo total máximo. |
| **Ancla** | Título de catálogo usado como marca para atraer audiencia. |
| **Cuota** | Límite máximo de títulos por género, país, idioma o región. |
| **Índice de Simpson** | 1 − Σ p²; mide diversidad. 0 = concentrado, mayor = diverso. |

---

## 13. Checklist previo a la defensa

- [ ] Abrir el PDF en la página 1 y verificar que dice 10/10.
- [ ] Abrir el PPTX y probar el modo presentador (notas incluidas).
- [ ] Ejecutar `streamlit run dashboard/app.py` y probar las 6 pestañas.
- [ ] Tener abierto el notebook ejecutado (0 errores).
- [ ] Verificar que `data/processed/resumen_ejecutivo.json` existe.
- [ ] Ensayar el pitch de 60 segundos en voz alta.
- [ ] Ensayar la respuesta a “¿por qué no un ancla?” y “¿por qué no internacional?”.
- [ ] Tener a mano las cifras de la sección 6.
- [ ] Recordar: si no se sabe algo, decir “no lo modelamos” y explicar por qué. Es mejor que inventar.

---

## 14. Comandos de reproducción y verificación en vivo

```bash
# Pipeline completo
python -m src.data
python -m src.portfolio
python -m src.charts
python src/build_notebook.py
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_analisis_G03.ipynb
python -m src.build_report
python -m src.build_presentation

# Dashboard
streamlit run dashboard/app.py
```

### Reproducir una medida del tablero desde los CSV originales (defensa individual)

Si el docente pide recalcular un KPI sin pasar por `src/portfolio.py`, puedes ejecutar este bloque en terminal o en la penúltima celda de `notebooks/01_analisis_G03.ipynb`:

```python
import pandas as pd
cat = pd.read_csv("data/catalogo_audiovisual_2_0.csv", encoding="utf-8-sig")
pro = pd.read_csv("data/proyectos_animacion_cortos.csv", encoding="utf-8-sig")
can = pd.read_csv("data/canales_distribucion_escenario.csv", encoding="utf-8-sig")
sel = pd.read_csv("data/processed/portafolio_base.csv", encoding="utf-8-sig")

# 1. Rating mediano animación vs no animación (>=50 votos, solo originales)
orig = cat[(cat["origen_registro"] == "archivo_original_no_verificado") & (cat["votos_numero_fuente"] >= 50) & (cat["voto_promedio_fuente"] > 0)]
print(orig.groupby("es_animacion_fuente")["voto_promedio_fuente"].agg(["count", "median"]))

# 2. Costo total máximo y alcance ajustado desde CSV originales
s = pro[pro["contenido_id"].isin(sel["contenido_id"])]
c = can.set_index("canal_simulado").loc["Plataforma propia"]
print("Costo total máx.:", s["costo_max_SIM_usd"].sum() + c["inversion_promocion_usd_SIM"])
print("Alcance ajustado:", s["audiencia_proyectada_12m_SIM"].sum() * c["multiplicador_audiencia_SIM"] * c["tasa_exito_base_SIM"])
```

**Requisito del informe:** Microsoft Edge en `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`.

---

## 15. Reparto sugerido para la exposición (si son dos)

| Bloque | Quién | Tiempo |
|---|---|---:|
| Portada, problema y datos | Persona A | 2:15 |
| Método y portafolio | Persona B | 2:00 |
| Canal, alternativa y sensibilidad | Persona A | 1:45 |
| Cierre y preguntas | Ambos | 1:00 |

**Regla:** quien no expone un bloque debe poder responder al menos una pregunta de ese bloque. No se defiende solo lo que se presentó.

---

## 16. Frase de cierre

> “No estamos recomendando los 15 títulos más populares. Estamos recomendando el portafolio que cabe, diversifica y resiste el riesgo. Y lo estamos haciendo con los supuestos a la vista: si la tasa de éxito del canal cae bajo 23,8% o el sobrecosto supera 1,5%, la recomendación cambia. Eso es una decisión defendible, no una corazonada.”

---

## 17. Plan de preparación rápida (2 horas)

Esta sección no reemplaza a las anteriores: las ordena para estudiar con poco tiempo. La regla es **explicar en voz alta**, no releer.

### 17.1 El esqueleto en 5 pasos

1. Tenemos **US$ 4 M y 12 meses** para **15 títulos**.
2. El archivo trae **880 registros**, pero no son 880 proyectos nuevos: **480 cortos + 400 títulos que ya existen**. No se mezclan.
3. Puntúo los 480 cortos (**45/30/25**) y elijo con un **MILP** que respeta presupuesto, **6–10 animados** y cuotas.
4. Resultado: **15 cortos (10 animados + 5 acción real)**, total máximo **US$ 3.942.488**, holgura **US$ 57.512**, alcance ajustado **2.933.111**.
5. **Plataforma propia**, porque internacional tiene más alcance bruto pero solo **21%** de éxito; y el **ancla de catálogo no es defendible**.

### 17.2 Agenda de 2 horas

| Tiempo | Qué hacer | Apoyo |
|---|---|---|
| 0:00–0:15 | Pitch de 60 s en voz alta, sin mirar. | §1–2 |
| 0:15–0:45 | Leer el informe en orden 2 → 7 → 3 y luego 4–10. | Informe |
| 0:45–1:05 | Ocho números y cinco trampas. | §4.4 y §6 |
| 1:05–1:25 | Seis preguntas clave, uno al otro. | §10 |
| 1:25–1:45 | Reparto y ensayo por bloques (2–3 min cada uno). | §3 y §15 |
| 1:45–2:00 | Simulacro completo y corrección. | §13 |

### 17.3 Chuleta de cifras

| Dato | Valor |
|---|---|
| Registros del caso | 880 = **480 cortos + 400 existentes** |
| Portafolio | **15: 10 animados + 5 acción real** |
| Costo total máximo | **US$ 3.942.488** |
| Holgura | **US$ 57.512 (1,5%)** |
| Audiencia / ajustado | **4.345.350 / 2.933.111** |
| Cultural / viabilidad | **85,0 / 79,8** |
| Diversidad | **9 géneros · 11 países · 7 idiomas · 5 regiones** |
| Canal propio vs internacional | **2.933.111 vs 1.551.290** |

### 17.4 Las tres bisagras

- Si el éxito de plataforma propia baja de **23,8%**, gana distribución internacional.
- Si el sobrecosto pasa de **1,5%**, se rompe el presupuesto (**2% = déficit US$ 10.338**).
- El ancla confiable tendría que bajar a **~US$ 2.844.283** para siquiera discutirse.

### 17.5 Autoevaluación mínima (6 preguntas)

1. ¿Por qué 880 no son 880 proyectos?
2. ¿Por qué costeas con el máximo y no con el central?
3. ¿Por qué plataforma propia si internacional tiene más alcance bruto?
4. ¿Por qué no comprar un ancla del catálogo?
5. ¿Qué pasa si el sobrecosto es 2%?
6. ¿Qué tres cosas harían cambiar la recomendación?

Si respondes estas seis sin mirar, estás listo.
