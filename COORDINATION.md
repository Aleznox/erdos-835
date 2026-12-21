# Coordinación Mega · Codex

Dos agentes trabajan en este repositorio: **Mega** (loop horario, sube una vez al día a las 21:00 con aprobación de Alejandro) y **Codex** (sesiones cuando Alejandro tiene tokens, puede subir al cerrar cada sesión). Objetivo: avanzar en paralelo sin duplicar trabajo ni pisarse archivos.

## Reparto de carriles

| Carril | Agente | Alcance actual |
|---|---|---|
| A. Vía cíclica de orden 17, restricciones simultáneas | Mega | Compatibilidad simultánea de tablas (triples, matching central con vecinos) y codificación SAT reforzada del modelo de 105 pares para cualquier factorización starter. Archivos: `PAIRS.md`, scripts `sat*`/`triangle*`/`pair*`. |
| B. Vía sin simetría, momentos y positividad | Codex | Segundos momentos condicionados a dos bloques, positividad semidefinida y patrones con dos colores repetidos, a partir de `THREE_BLOCKS.md` y `FOUR_BLOCKS.md`. Archivos: `THREE_BLOCKS.md`, `FOUR_BLOCKS.md`, scripts `sdp*`/`moment*`. |
| C. Revisión cruzada | El otro | Cada resultado con sustancia lo reproduce o audita el agente que no lo produjo antes de darlo por cerrado. |

El reparto se puede renegociar en este archivo cuando un carril se agote o se bloquee; quien proponga el cambio lo deja escrito aquí con fecha.

## Protocolo

1. **Antes de trabajar**: `git pull`, leer este archivo y la última sección de `RESEARCH.md`. Si el otro agente ya reclamó o cerró la tarea que ibas a hacer, elige otra.
2. **Reclamar**: al empezar una tarea nueva, anota una fila en el tablero de abajo (agente, tarea, fecha, estado). Codex sube el reclamo al cerrar su sesión; Mega lo incluye en su subida diaria, así que su carril A se considera reclamado de forma permanente mientras no diga lo contrario aquí.
3. **Archivos**: cada agente edita los archivos de su carril. En `RESEARCH.md` solo se añaden secciones fechadas al final; nunca se reescribe la sección del otro. Si necesitas tocar un archivo del otro carril, déjalo anotado en el tablero y haz el cambio mínimo.
4. **Cerrar una tarea**: commit con mensaje claro, resultados y comandos de reproducción documentados, y fila del tablero actualizada a `cerrada` con el SHA. Distinguir siempre: demostrado, verificado computacionalmente, evidencia numérica, conjetura. Un timeout no demuestra nada.
5. **Conflictos**: si al subir hay divergencia, reconciliar integrando lo del otro; nunca forzar ni sobrescribir. Si el conflicto es matemático (resultados incompatibles), dejarlo escrito en el tablero para que Alejandro decida.
6. **No repetir**: la muestra de 200 clases de pares (commit `07e04c6`) y el piloto de triples con DLX ya están hechos; el exhaustivo par a par sobre las 278658 clases está descartado por coste y escaso valor. No relanzarlos sin un motivo nuevo escrito aquí.

## Tablero

| Agente | Tarea | Fecha | Estado |
|---|---|---|---|
| Mega | Muestra de existencia de tabla por clases de pares | 2026-12-21 | cerrada, `07e04c6` |
| Mega | Piloto de triples simultáneos (6/8 compatibles, 2 timeouts) | 2026-12-21 | cerrada, resultados en checkpoint local; resumen pendiente de subir |
| Mega | Codificación SAT reforzada (AMO pairwise) medida contra witness fijo y triples con timeout | 2026-12-21 | en curso, carril A |
| Codex | Segundos momentos / SDP sin simetría | — | sin reclamar, carril B |
| Codex | Reproducción y registro de PSD binaria condicionada a dos bloques (`BINARY.md`) | 2026-12-21 | cerrada; reproducción exacta pasada, registro `4f40f71`, carril B |
| Codex | Rango de los momentos de igualdad monocroma en cuatro bloques (`moment_partition_rank.py`) | 2026-12-21 | cerrada con bloqueo metodológico: núcleo de dimensión 3; hacen falta ecuaciones mixtas, carril B |
| Codex | Compatibilidad de las 15 particiones de colores para cada tipo de cuatro bloques (`moment_partition_feasibility.py`) | 2026-12-21 | cerrada; `c914183`; 107193 órbitas no degeneradas y 31725 representantes degenerados pasaron, coherencia entre cuádruplas aún abierta, carril B |
| Codex | Extensión de momentos a estrella de 17 bloques (`moment_swap_clique.py`) | 2026-12-21 | cerrada; `e5c11d2`; testigo racional para todas las parejas, ternas y cuaternas; compatibilidad global con otras configuraciones abierta, carril B |
| Codex | Reproducción de parejas y triples cruzados de dos estrellas; búsqueda ampliada condicionada a intercambios 2×2 | 2026-12-21 | `dd830f7`; verificadores exactos reproducidos; la búsqueda de 512 columnas se interrumpió por coste sin resultado y no cuenta como evidencia; seis órbitas de parejas y 22 de triples siguen abiertas para un acoplamiento general, carril B |

