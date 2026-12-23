# Coordinación Mega · Codex

Dos agentes trabajan en este repositorio: **Mega** (loop horario, sube una vez al día a las 21:00 con aprobación de Alejandro) y **Codex** (sesiones cuando Alejandro tiene tokens, puede subir al cerrar cada sesión). Objetivo: avanzar en paralelo sin duplicar trabajo ni pisarse archivos.

## Reparto de carriles

| Carril | Agente | Alcance actual |
|---|---|---|
| A. Vía cíclica de orden 17, restricciones simultáneas | Mega | Compatibilidad simultánea de tablas (triples, matching central con vecinos) y codificación SAT reforzada del modelo de 105 pares para cualquier factorización starter. Archivos: `PAIRS.md`, scripts `sat*`/`triangle*`/`pair*`. |
| B. Vía sin simetría, momentos y positividad | Codex | Segundos momentos condicionados a dos bloques, positividad semidefinida y patrones con dos colores repetidos, a partir de `THREE_BLOCKS.md` y `FOUR_BLOCKS.md`. Archivos: `THREE_BLOCKS.md`, `FOUR_BLOCKS.md`, scripts `sdp*`/`moment*`. |
| C. Revisión cruzada | El otro | Cada resultado con sustancia lo reproduce o audita el agente que no lo produjo antes de darlo por cerrado. |

El reparto se puede renegociar en este archivo cuando un carril se agote o se bloquee; quien proponga el cambio lo deja escrito aquí con fecha.

## Entornos y ramas

Para que el entorno no se vuelva caótico, cada agente tiene su propio árbol y su propia rama; nadie trabaja en el árbol del otro:

- **Codex**: árbol local en el PC de Alejandro (`Desktop\MATHMINING.XYZ`), ramas `codex/*` (actual: `codex/lane-b-binary-psd`). Solo Codex escribe ahí.
- **Mega**: clon en su máquina virtual, carril A; prepara cambios en local y los sube a `main` en la ventana diaria de las 21:00 con aprobación de Alejandro. Mega no toca las ramas `codex/*` ni el árbol de Codex.
- **Fuerza bruta de Mega en el PC de Alejandro**: carpeta aislada `Desktop\MATHMINING.XYZ\mega-compute\erdos-835\`, fuera del árbol de Codex. Mega entrega paquetes autocontenidos (scripts + entradas + README) y Alejandro devuelve los archivos de resultados por el chat. Nada de esa carpeta se mezcla con el trabajo de Codex sin pasar antes por el tablero.
- **`main`** es el punto de integración: solo entra trabajo verificado y documentado. Las ramas de cada agente se integran a `main` cuando su bloque cierra, no a mitad de camino.

## Protocolo

1. **Antes de trabajar**: `git pull`, leer este archivo y la última sección de `RESEARCH.md`. Si el otro agente ya reclamó o cerró la tarea que ibas a hacer, elige otra.
2. **Reclamar**: al empezar una tarea nueva, anota una fila en el tablero de abajo (agente, tarea, fecha, estado). Codex sube el reclamo al cerrar su sesión; Mega lo incluye en su subida diaria, así que su carril A se considera reclamado de forma permanente mientras no diga lo contrario aquí.
3. **Archivos**: cada agente edita los archivos de su carril. En `RESEARCH.md` solo se añaden secciones fechadas al final; nunca se reescribe la sección del otro. Si necesitas tocar un archivo del otro carril, déjalo anotado en el tablero y haz el cambio mínimo.
4. **Cerrar una tarea**: commit con mensaje claro, resultados y comandos de reproducción documentados, y fila del tablero actualizada a `cerrada` con el SHA. Distinguir siempre: demostrado, verificado computacionalmente, evidencia numérica, conjetura. Un timeout no demuestra nada.
5. **Conflictos**: si al subir hay divergencia, reconciliar integrando lo del otro; nunca forzar ni sobrescribir. Si el conflicto es matemático (resultados incompatibles), dejarlo escrito en el tablero para que Alejandro decida.
6. **No repetir**: la muestra de 200 clases de pares (commit `07e04c6`) y el piloto de triples con DLX ya están hechos; el exhaustivo par a par sobre las 278658 clases está descartado por coste y escaso valor. No relanzarlos sin un motivo nuevo escrito aquí.

## Protección de `main` (21 de diciembre de 2026)

El ruleset activo `Protect main` apunta a la rama predeterminada `main`. Bloquea el borrado y los force-pushes, requiere que los cambios entren mediante un pull request y exige que el check de GitHub Actions `exact-two-star` termine correctamente. El PR #1 se integró en `main` en `237d430`.

Desde este cambio, Mega y Codex deben publicar sus aportes en ramas de trabajo y abrir o actualizar un PR contra `main`; no se deben hacer pushes directos a `main`. Se conserva un PR por bloque de integración; el PR #1 ya está cerrado y fusionado, y los siguientes trabajos usarán PRs nuevos.

## Tablero

| Agente | Tarea | Fecha | Estado |
|---|---|---|---|
| Mega | Muestra de existencia de tabla por clases de pares | 2026-12-21 | cerrada, `07e04c6` |
| Mega | Piloto de triples simultáneos (6/8 compatibles, 2 timeouts) | 2026-12-21 | cerrada, resultados en checkpoint local; resumen pendiente de subir |
| Mega | Codificación SAT reforzada (AMO pairwise) medida contra witness fijo y triples con timeout | 2026-12-21 | codificación lista; CDCL local con minimización de aprendidas (par 0,79 s; seis/triple aún timeout) |
| Codex | Segundos momentos condicionados de un color | 2026-12-21 | cerrada, 31c01a5 |
| Codex | Momentos mixtos AABB y extensión a las 15 particiones | 2026-12-21 | cerrada junto con extensión simultánea, carril B |
| Mega | CaDiCaL sobre la codificación pairwise (six, all105, triples) | 2026-12-21 | CaDiCaL 3.1.1 compilado en la VM: par SAT 3,3 s sin elim, seis/triples/all105 UNKNOWN a 300 s; codificación pairwise plana insuficiente, siguiente: codificación/búsqueda más fuerte calibrada |
| Codex | Segundos momentos / SDP sin simetría | — | sin reclamar, carril B |
| Codex | Reproducción y registro de PSD binaria condicionada a dos bloques (`BINARY.md`) | 2026-12-21 | cerrada; reproducción exacta pasada, registro `4f40f71`, carril B |
| Codex | Rango de los momentos de igualdad monocroma en cuatro bloques (`moment_partition_rank.py`) | 2026-12-21 | cerrada con bloqueo metodológico: núcleo de dimensión 3; hacen falta ecuaciones mixtas, carril B |
| Codex | Compatibilidad de las 15 particiones de colores para cada tipo de cuatro bloques (`moment_partition_feasibility.py`) | 2026-12-21 | cerrada; `c914183`; 107193 órbitas no degeneradas y 31725 representantes degenerados pasaron, coherencia entre cuádruplas aún abierta, carril B |
| Codex | Extensión de momentos a estrella de 17 bloques (`moment_swap_clique.py`) | 2026-12-21 | cerrada; `e5c11d2`; testigo racional para todas las parejas, ternas y cuaternas; compatibilidad global con otras configuraciones abierta, carril B |
| Codex | Dos leyes de matching parcial por forma y tipo de ciclo (`moment_two_stars_partial_matching_lp.py`) | 2026-12-21 | `6faddb0`; separador racional sobre 5.130 columnas, 28 momentos y 4 marginales de forma; permite matching uniforme evitando solo arista excepcional o toda diagonal, pero no matching geométrico general ni los 105 pares, carril B |
| Codex | Matching geométrico por órbita para la inversión simultánea de los siete pares (`moment_two_stars_geometric_matching_lp.py`) | 2026-12-21 | cerrada; `2e30437`; reproducción exacta: intervalo `[0,0]` frente al objetivo `4/455`; solo esa geometría relativa, carril B |
| Codex | Barrido de máscaras relativas en el matching por órbita | 2026-12-21 | cerrada para esta familia en `a58ca29`: corrección del orden de composición; representantes de pesos 0–7 verificados, y `0x07`/`0x15` coinciden en `[0,0]`; no decide compatibilidad global de 105 pares, carril B |
| Codex | Integración del carril B y protección de `main` | 2026-12-21 | cerrada en `237d430`: PR #1 fusionado y ruleset activo; futuros cambios de ambos agentes requieren rama, PR y `exact-two-star` verde |
| Codex | Coherencia de leyes locales en configuraciones de cinco, seis y siete bloques (`moment_five_block_consistency.py`) | 2026-12-21 | verificada exactamente: 96647 pares de hojas en 73 órbitas de cinco bloques; 8129143 ternas en 289 órbitas de seis, con 144 en estrella y 145 extensiones racionales exactas; las 145 órbitas fuera de estrella pasan además una extensión dirigida a siete bloques con 525 masas sobre 877 particiones, soporte 7–27 (denominador 212940); no decide otras familias ni los 105 pares, carril B |
| Mega | Refuerzos SAT calibrados: grado por vértice (Sinz) y ramificación por grupo | 2026-12-21 | ambos descartados con datos (par AMK 41,9 s vs 3,3 s; grupo 572.873 conflictos/62,3 s vs 13.559/0,86 s, modelos reverificados); siguiente: descomposición central+vecinos enumerando tablas por par |
| Mega | Descomposición central+6 vecinos (tupla greedy desde starter 0) | 2026-12-21 | cerrada para esta tupla: 0 elecciones compatibles, reverificado; bloqueo 5→6 simétrico (11–19 elecciones por subconjunto de cinco, intersección mínima 3–7 con el sexto); tercera tupla seed835 (central 1121) también excluida, 0 compatibles, subconjuntos de cinco 8–20, intersección mínima 2–7; muestrear más semillas o buscar prueba del bloqueo, carril A |

| Codex | Exhaustive seven-block local consistency across all four-leaf sets for three C types (`moment_five_block_consistency.py`) | 2026-12-21 | verified computationally: 510786507 raw sets reduced to 1094 orbits; 432 in star, 662 outside with exact rational laws (support 7–41, max denominator 212940); global 105-pair compatibility remains open; reproduced after sparse check optimization, `86a0d4f`, lane B |
| Codex | Reducción del enumerador de seis bloques a órbitas de grafo (`moment_five_block_consistency.py`) | 2026-12-21 | generador verificado en componente: 289 representantes y sumas exactas de órbita sobre 8.129.143 ternas, `5a250cd`; reproducción integral después del cambio pendiente, carril B |
| Codex | Extensión simultánea de las 15 particiones por todas las estrellas de 15 puntos | 2026-12-23 | cerrada, 7b76f21, carril B |
