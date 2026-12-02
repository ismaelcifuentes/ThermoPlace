# Informe final: estructura y reparto

**Pitch:** viernes 27 de noviembre, 5 minutos, en inglés, lo presenta **solo Eimi**. **Entrega final (cambio acordado con el docente el 2 de diciembre, sin video):** el código actualizado en GitHub y un PDF con título, integrantes, descripción, componentes implementados y link al repositorio. Cada integrante sube a Moodle el mismo PDF: [`docs/ThermoPlace_final_report.pdf`](../ThermoPlace_final_report.pdf) (Parte I: resumen del proyecto; Parte II: este informe). Se arma con `docs/report/pdf/build.sh`.

**Formato.** Cada sección se escribe en Markdown en `docs/report/` (como ya están `INTRODUCTION.md`, `RELATED_WORK.md` y `METHOD.md`). Ismael las junta en un solo PDF. Extensión objetivo: **8–10 páginas** más referencias y apéndice. Todos los números de resultados salen de corridas con **`v1.0`**.

## Estructura

| # | Sección | Archivo | Responsable | Estado | Contenido |
|---|---|---|---|---|---|
| — | Title, authors, **Abstract** | `pdf/part1.md` | Ismael | listo: la Parte I del PDF hace de resumen | Descripción del proyecto, componentes, cómo correrlo y resultados principales |
| 1 | **Introduction** | `INTRODUCTION.md` | Eimi | listo (#42, #43) | Actualizar contribuciones 2–4 con los números de `v1.0`; completar el punto 4 (GSRC) |
| 2 | **Related work** | `RELATED_WORK.md` | Eimi | listo (ref. [12] verificada en dblp) | Revisar la referencia [12] marcada `[CHECK]` |
| 3 | **Method** | `METHOD.md` §1–6 y §8 | Ismael | listo | §8 (Implementation) pasa a ser 3.7 |
| 4 | **Validation against HotSpot** | `VALIDATION_SECTION.md` | Ismael (con números de José) | listo (#39) | Sale de `METHOD.md` §7 + `VALIDATION.md` con `v1.0`: calibración (h, R), error por grilla, potencia desigual, J17 |
| 5 | **Experimental setup** | `SETUP.md` | José | listo (#40) | Benchmarks y outlines (MCNC; GSRC 15 %), potencia (seed, rangos), parámetros de SA, métricas, máquina y tiempos, comandos y `v1.0` |
| 6.1 | **Results: area and wirelength** | `RESULTS_SECTION.md` | Eimi | listo (#41) | E10: aleatorio vs SA vs SA largo; publicados [B\*-tree, Fast-SA]; **ablación** penalización cuadrática vs lineal |
| 6.2 | **Results: area–temperature trade-off** | `RESULTS_SECTION.md` | Eimi | listo (#41) | E13 con `v1.0`: tabla + figura de Pareto; base del paquete vs parte que depende de la colocación |
| 6.3 | **Results: power sensitivity** | `RESULTS_63.md` (se junta al armar el PDF) | José | listo (#40, #44) | E14 + J17: el peso térmico baja la Tmax también en HotSpot (ami33); límite en ami49 |
| 6.4 | **Results: scalability** | `RESULTS_SECTION.md` | Eimi | listo (#41) | E6: tiempo vs n (≈ n^2,7), espacio muerto, n100 al 15 % |
| 7 | **Conclusions and limitations** | `CONCLUSIONS.md` | Ismael | listo (#39, #43, #45) | Respuesta a la pregunta de investigación, límites, trabajo futuro (contorno O(n), Fast-SA, potencia real) |
| — | **References** | (al juntar) | Eimi, Ismael | listo: 20 referencias, una sola numeración (`pdf/assemble.py`) | Una sola numeración para todo el informe, estilo IEEE |
| A | **Appendix: reproducibility and contributions** | `pdf/part1.md` | Ismael | listo: secciones B, C y E de la Parte I | Cómo compilar y repetir cada tabla con `v1.0`; tabla de quién hizo qué |

## Figuras

| Fig. | Qué muestra | Sección | Responsable |
|---|---|---|---|
| 1 | El ciclo del método: B\*-tree → movida → empaquetado → costo → Metropolis | 3 | Ismael |
| 2 | Ejemplo de B\*-tree de 5 bloques y su floorplan | 3.2 | Ismael |
| 3 | Floorplan final de ami33 y su mapa de calor, lado a lado | 3.6 | José |
| 4 | Error contra HotSpot y tiempo según el tamaño de la grilla | 4.3 | José |
| 5 | ami33 con peso térmico 0 y 0,25, misma escala | 4.5 | José |
| 6 | Curva de convergencia del SA (ami33) | 6.1 | José |
| 7 | Frente de Pareto área vs. Tmax (E13) | 6.2 | Eimi |
| 8 | Tiempo de SA vs número de bloques (GSRC) | 6.4 | Eimi |

Las figuras van en `docs/figures/` (SVG o PNG), con un título que diga el resultado, no solo el tema.

## Calendario (como fue)

| Fecha | Qué se hizo |
|---|---|
| 24–27 nov | Secciones del informe con `v1.0` (PR #36 a #46) |
| **vie 27 nov** | **Pitch** (presentó Eimi, 5 min) |
| 2 dic | El docente cambia la entrega: sin video. PDF final, pruebas de `tools/` (#47), Tabla 4.1 completa con las corridas de José, licencia MIT (#48) |
| **3 dic** | **Entrega:** cada uno sube el PDF a Moodle |

## Pitch del viernes 27 (5 min, Eimi)

Canva "ThermoPlace Pitch", 7 diapositivas, unos 40 s cada una. Solo números de `v1.0` que estén en el informe.

| # | Diapositiva | Mensaje |
|---|---|---|
| 1 | Gancho | Chips don't run out of transistors. They run out of cooling. |
| 2 | Qué es ThermoPlace | B\*-tree + SA + modelo térmico rápido (figura 3) |
| 3 | Validación | 0.53 °C from HotSpot, at least 40× faster (figura 4) |
| 4 | Floorplans | 1.245 vs 1.27 mm² en ami33; cabe en el outline sin término térmico |
| 5 | Temperatura | −3.7 °C en el hot spot de ami33, confirmado por HotSpot (figura 3b); ami49 no baja |
| 6 | Velocidad | ami33 en ~11 s con temperatura; 300 bloques en 155 s |
| 7 | Cierre | Open. Tested. Validated. Repo y equipo |

## Reglas

- **Inglés**, frases cortas, un número con su unidad en cada afirmación de resultados.
- Cada número de resultados debe estar en `RESULTS.md` o `VALIDATION.md` y venir de `v1.0`.
- Cita de otros trabajos: solo lo que dice el paper (y en qué tabla o sección).
- Una rama y un PR por sección (`<nombre>/report-<sección>`); los demás comentan en el PR.
