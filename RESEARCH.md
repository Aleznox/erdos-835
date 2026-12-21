# Erdős 835 · 2026-12-20

Enunciado, referencias y prueba en README.md. Catálogo consultado en https://github.com/teorth/erdosproblems/blob/main/data/problems.yaml y https://erdosproblemaday.com/problem/835. El informe https://erdosproblemaday.com/report/835 describe la barrera LS(4,5,21). La contribución https://erdosproblemaday.com/submission/6ww239 trata recuentos distintos.

Resultado parcial para k=16 enviado con código a erdosproblemaday.com/submit como Aleznox, recepción qeqmx9. Revisión externa y novedad pendientes. Repositorio público creado en https://github.com/Aleznox/erdos-835. La prueba y el código se remitieron íntegros por formulario antes de crear el repositorio.

La hipótesis inicial de que la acción libre del núcleo implicaba orden divisor de 16 tenía una laguna (solo implica divisor de 32). El revisor propuso usar las nueve aristas fijas, que excluyen todo núcleo no trivial. Revisó también Sylow y el doble conteo sin objeciones. python check.py reproduce la tabla, tras corregir una comparación sensible al orden. No se ha demostrado existencia ni imposibilidad general.

Siguiente paso matemático: para el ciclo de orden 17 fijar 14 de los 15 puntos fijos y enumerar las factorizaciones en emparejamientos de K18 compatibles con la rotación simultánea de colores. Exigir compatibilidad entre los 15 núcleos de tamaño 14 por las extensiones de cada intersección de tamaño 13. Incluso excluir esta simetría dejaría abierto el caso asimétrico.


## Experimento de orden 17

Supongamos que existe una simetría de orden 17. Por el teorema del README fija un conjunto F de 15 puntos y rota los otros 17 y los colores. Identificamos ambos ciclos con los residuos módulo 17 de forma que sumar 1 sea la simetría y F unido al punto 0 tenga color 0.

Para cada x de F, quitamos x y añadimos dos puntos del ciclo. Las parejas de color 0 forman un emparejamiento perfecto de los residuos no nulos. En efecto, cada estrella de extensiones de F menos x con un punto u del ciclo contiene exactamente una extensión de color 0. Si u es cero se completa con x. En los demás casos se completa con otro residuo. Cada distancia circular de 1 a 8 aparece una vez porque cada órbita por traslación contiene un solo representante de color 0. Los 15 emparejamientos particionan las 120 aristas entre residuos no nulos por la condición arcoíris en F unido a cada pareja.

Al quitar x e y, las ternas de color 0 deben cubrir una vez cada pareja de los 17 residuos salvo las aristas de esos dos emparejamientos. Esto se deduce extendiendo F sin x ni y unido a cada pareja. Las otras dos extensiones posibles reponen x o y. Además las ternas deben representar las 40 órbitas por traslación.

witness.json contiene los 15 emparejamientos y 40 ternas para el primer par de índices (0,1). Los índices de F y los residuos pertenecen a conjuntos distintos. El revisor comprobó además los 161 bloques por color de esta restricción. Ejecutar python verify.py para comprobar el certificado sin dependencias. Para repetir la búsqueda, instalar python-sat==1.9.dev27 y ejecutar python layers.py con Python 3.13. El programa enumera 3857 emparejamientos candidatos, usa cobertura exacta y escribe regenerated.json. Una selección distinta de emparejamientos podría no extenderse. Ningún fallo de búsqueda demuestra imposibilidad.

Este testigo muestra que las condiciones locales anteriores son compatibles para un par. Se interrumpió la búsqueda exploratoria para pares adicionales sin deducir nada del tiempo transcurrido. El siguiente paso es exigir que, para cada terna, los pares de índices que la utilizan sean disjuntos y cubran exactamente los índices cuyo emparejamiento no contiene ninguna arista de la terna. Son 105 pares que deben coordinarse antes de tratar la cuarta capa.
## Actualización del 20 de diciembre de 2026

**Resultado de los 105 pares.** PAIRS.md y audit.py distinguen posibilidad individual y simultánea. individual.json verifica los 105 por separado. Su combinación presenta 2931 incidencias sobrantes. El primer intento con SAT agotó 30000 conflictos con la tabla inicial fija y otros 30000 sin ella, sin decidir. La relajación dio residuos inferiores a 5·10^−13, únicamente evidencia numérica. La búsqueda exhaustiva posterior resuelve la cuestión para estos emparejamientos. Aun dejando libres todas las tablas de ternas, es imposible satisfacer los seis pares (0,y), y entre 1 y 6. Se reprodujo el cálculo completo en una carpeta limpia. El revisor comprobó por separado las 2917 tablas generadas y las combinaciones, sin repetir la generación exhaustiva.

**Resultado general.** INVOLUTIONS.md demuestra la identidad de las transversales para cualquier emparejamiento y excluye las involuciones si k es múltiplo de cuatro. Para k=16 el orden del grupo divide 15, 17 o 21. La vía anterior que enumeraba configuraciones diédricas se detuvo tras 74 de 140 representantes porque el argumento general ya las excluye. No se usó esa enumeración parcial como prueba. El revisor comprobó la deducción algebraica y el argumento de grupos.

**Límite y siguiente paso.** No se ha descartado una solución asimétrica ni se han cubierto los demás k. Para la vía cíclica de orden 17, starter_count.py cuenta 4457408 pares no ordenados de emparejamientos disjuntos, en 278658 órbitas por multiplicadores. Son posibles entradas del cálculo, sin garantía de que se extiendan a particiones. La siguiente reducción consiste en buscar restricciones para un emparejamiento central y todos sus vecinos, antes de enumerar tablas para cada órbita. En paralelo conviene aplicar la identidad de transversales a distintas particiones sin suponer simetría.

El formulario confirmó la recepción de la ampliación con identificador kyjrfw. La primera copia tenía caracteres mal codificados en los documentos. Se corrigió la codificación de las cuatro notas sin cambios en el código ni en los resultados.
## 21 de diciembre de 2026 · Tres bloques sin hipótesis de simetría

GitHub ya muestra correctamente los símbolos. El formulario confirmó con jzdre3 la petición privada de asociar los enlaces corregidos a kyjrfw. No consta que la hayan aplicado.

THREE_BLOCKS.md demuestra que para k par desde 16 existen tablas probabilísticas compatibles en grupos de tres bloques que superan las identidades de extensión y el test de matrices de covarianza condicional descrito. Una coloración real impondría esas mismas tablas al permutar los puntos. La revisión adversarial confirmó la demostración, incluida la resta de la media condicional y la unicidad sin permutar colores. No se conoce todavía un acoplamiento global.

El primer enumerador omitía tipos al limitar en exceso la cuarta celda. La prueba por complementos lo detectó. three.py corrige el límite y verifica que las órbitas suman todo el espacio. Para k=16 cubre 4401 tipos y 4320 extensiones y confirma también integridad por asignación de colores. Pasaron los controles finitos para k=2,4,6,10,12,16,18,22,28,30. La demostración general de positividad empieza en 16.

Siguiente paso sin simetrías: añadir un cuarto bloque. En el ensayo preliminar sobre la sección de patrones de paridad par, imponer una transformación de Hadamard en puntos de evaluación no dio contradicción entera. Para k=16 el sistema muestreado dejó 13 parámetros libres. Falta imponer las condiciones fuera de esa sección y las restricciones positivas para dos bloques fijados. La referencia de contexto es https://arxiv.org/abs/1703.05171.

El envío de la prueba de tres bloques quedó registrado con ztd629. Los códigos de recepción aún no dan acceso a páginas públicas de los resultados.

## Cuatro bloques de un solo color

Se generaron todas las ecuaciones de extensión de una terna monocroma por un conjunto de 15 puntos. La eliminación racional experimental dejó 13 parámetros en k=16. La primera aproximación en coma flotante sufrió cancelación y produjo recuentos negativos. Escalar antes de reducir la base con enteros permitió encontrar una semilla factible. En k=4 y k=6 se controló el procedimiento en diseños conocidos.

El certificado de FOUR_BLOCKS.md parte de 48 valores y reconstruye los 107193 recuentos desconocidos. Comprueba con enteros las 778071 ecuaciones, la divisibilidad por estabilizadores y el total global. El revisor comprobó los recuentos y señaló una dependencia del orden canónico al eliminar bloques repetidos. Se cambió el algoritmo para borrar explícitamente una copia de un par equivalente.

Bloqueo concreto de esta vía para k=16. Las condiciones anteriores admiten una solución, luego no pueden descartar un diseño. El resultado de los 105 pares sigue limitado al ejemplo de witness.json. El siguiente paso es probar positividad semidefinida de los segundos momentos condicionados a dos bloques y añadir los patrones con dos colores repetidos. Ni el certificado ni la dimensión experimental establecen existencia de un diseño.

La regeneración tras la corrección reprodujo los resultados, incluido el total global. Publicado en GitHub en c70445b y enviado como parcial con referencia nhw29k. Se solicitó que puedan agruparlo con ztd629. Pendiente de evaluación.

## 21 de diciembre de 2026 · Muestra de representantes de pares

Se reprodujeron los conteos de la vía de orden 17: 3857 starters, 4457408 pares de starters disjuntos y 278658 clases por multiplicadores (278518 de tamaño 16 y 140 de tamaño 8). `starter_pair_orbits.py` ahora puede exportar un representante determinista por clase y `pair_sample.py` verifica independientemente que las órbitas de los representantes particionan todos los pares disjuntos, expandiendo cada órbita y comparándola con una enumeración desde cero.

Muestra sistemática sin aleatoriedad, estratificada por tamaño de clase: 20 clases de tamaño 8 y 180 de tamaño 16. Para cada representante se buscó una tabla de ternas del par (cobertura exacta de 456 candidatas y 160 columnas) con el contador en C `enumerate.c`, al que se añadió un tope opcional de conteo. Contar más allá de la primera tabla resultó desproporcionadamente caro en este orden de búsqueda, así que la muestra usa tope 1, es decir, existencia. Las 200 clases muestreadas tienen tabla, sin timeouts a 60 segundos por clase; cada primera tabla se reverificó en Python desde las definiciones. Nodos por clase: mediana 1824955, media 2259164, máximo 11399418. Tiempo por clase en la máquina virtual usada: mediana 2,12 s, media 2,49 s, máximo 12,05 s.

Esto es evidencia de que la existencia par a par podría valer para todas las clases, no una demostración: la muestra es sistemática, no aleatoria, y una clase hipotética sin tabla exigiría agotar su árbol de búsqueda. Al ritmo medio muestreado, el exhaustivo sobre las 278658 clases costaría unas 193 horas en un núcleo así y probablemente no eliminaría ningún par, así que no es el siguiente paso. Siguiente paso: restricciones simultáneas, un matching central con todos sus vecinos en una factorización hipotética, o una codificación/solucionador más fuerte para el modelo SAT de los 105 pares. Detalle y comandos de reproducción en PAIRS.md.

## 21 de diciembre de 2026 · Condicionamiento y dos colores

BINARY.md y conditioned.py, publicados en 31c01a5 y enviados como anexo v97meq, verifican 7880 matrices con aritmética exacta. La revisión adversarial no encontró objeciones. El redondeo en coma flotante daba falsos pivotes negativos. La suma de dimensiones ponderada recupera el espacio armónico completo. La positividad condicional binaria no elimina la semilla de un color.

Para dos colores distintos, mixed.py cuenta conjuntamente las dos orientaciones AABB y BBAA. maff.py reduce 2284373 ecuaciones sobre 306545 incógnitas a 41 parámetros. mint.py encontró recuentos positivos para las incógnitas, mínimo 846694288, y verificó las ecuaciones. Resultado experimental pendiente de revisión. Siguiente paso: reconstruir las 15 particiones de cuatro posiciones por coincidencia de colores y comprobar marginales, no negatividad y extensión antes de estudiar covarianzas mixtas.

Reproducción de la prueba binaria con la biblioteca compilada según FOUR_BLOCKS.md: python quadgen.py 16 y python conditioned.py. Los experimentos mixtos son locales.

## 21 de diciembre de 2026 · Codificación SAT pairwise (carril A)

Todos los grupos exact-one de los modelos de 105 pares tienen tamaño
≤17, así que `sat_pairwise.py` los codifica con AMO pairwise sin
ninguna variable auxiliar: witness fijo 47.880 variables y 1.525.688
cláusulas (grupo máximo 14, se evitan 262.080 auxiliares del contador
secuencial) y any-starter 76.680 variables y 3.889.320 cláusulas
(grupo máximo 17, se evitan los 458.640 auxiliares ya conocidos, lo
que reverifica el censo de grupos). `sat_verify.py` comprueba
cualquier modelo desde las definiciones.

Sin solver SAT en la máquina de trabajo, se escribió un CDCL compacto
(`sat_cdcl.cpp`, estilo MiniSat) validado contra fuerza bruta en 800
CNF aleatorias pequeñas. Medido contra casos conocidos es débil en
cobertura exacta: una tabla de par del witness en 8,7 s con fase
inicial verdadera (timeout a 120 s con fase falsa; el contador DLX
tarda 0,11 s), y timeouts a 90 s en un triple que ya había hecho
timeout con DLX y en el caso UNSAT conocido de los seis pares. La vía
MILP (HiGHS) ni resolvió un par en 30 s. Nada de esto demuestra nada
nuevo sobre factorizaciones: la codificación queda lista para
CaDiCaL sobre los DIMACS generados, que es el siguiente paso exacto
antes de aplicar nada al modelo any-starter. Detalle en PAIRS.md.

## 21 de diciembre de 2026 · Minimización de aprendidas en el CDCL local (carril A)

Se añadió minimización de cláusulas aprendidas (Sörensson–Biere) a
`sat_cdcl.cpp`, validada contra fuerza bruta en 800 CNF aleatorias
pequeñas (2.400 corridas con variantes, 0 discrepancias). La tabla de
par del witness pasa de 86.355 conflictos / 8,6 s a 13.559 / 0,79 s
(fase inicial verdadera, modelo reverificado desde definiciones). Un
tope de aprendidas (`--learnt-cap 30000`) sube el caso UNSAT conocido
de los seis pares de 1,11M a 1,41M conflictos en 120 s, aún UNKNOWN;
el triple (69,1933,3054) sigue UNKNOWN a 60 s. Reinicio Glucose por
LBD, borrado por LBD y vigilado de nivel máximo se midieron peores en
estas instancias y quedan como opciones de ablación. Los timeouts no
demuestran nada: el siguiente paso sigue siendo CaDiCaL sobre los
DIMACS pairwise (seis/all105/any105). Detalle en PAIRS.md.

## 21 de diciembre de 2026 · CaDiCaL sobre la codificación pairwise (carril A)

Se compiló CaDiCaL 3.1.1 desde fuente en la máquina de trabajo y se
midió contra los casos conocidos. Por defecto: tabla de par del
witness SAT en 26,3 s (modelo reverificado desde las definiciones),
pero el caso UNSAT conocido de los seis pares y los dos triples que
habían hecho timeout con DLX quedan UNKNOWN a 180 s. La eliminación
acotada de variables perjudica en esta estructura exact-one: sin ella
(`--elim=false --sweep=false --factor=false`) el par baja a 3,3 s,
aun así por encima del CDCL local con minimización (0,79 s) y del DLX
(0,11 s); con esa configuración, seis, ambos triples y all-105 con
witness fijo siguen UNKNOWN a 300 s en paralelo. Los timeouts no
demuestran nada y el UNSAT de los seis pares sigue apoyándose en la
enumeración exhaustiva previa. Conclusión: un solucionador de
producción no rescata la codificación pairwise plana; el siguiente
paso es una codificación o búsqueda estructuralmente más fuerte
(restricciones redundantes implicadas, ramificación por columna/fila
tipo cobertura exacta, o descomposición), calibrada en los mismos
casos, antes de cualquier corrida any-starter. Detalle en PAIRS.md.
