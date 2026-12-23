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

## 21 de diciembre de 2026 · Reproducción de PSD condicionada a dos bloques

Reproduje `conditioned.py` con Python 3 y aserciones habilitadas. El programa primero repitió la regeneración/verificación de cuatro bloques (`107193 778071 85526451216`) y después comprobó para las ocho distancias de los dos bloques fijados los cuatro eventos de bits. Los tamaños de familias de matrices comprobadas fueron 88, 336, 456, 956, 1024, 1640, 1440 y 1940; las inercias reportadas fueron no negativas y la ejecución terminó con `All binary checks passed`.

**Demostrado en BINARY.md:** dado el certificado entero de `FOUR_BLOCKS.md` y las ecuaciones de extensión allí probadas, las leyes binarias locales hasta orden cuatro son consistentes; para cada evento positivo que fija los dos indicadores, la matriz de segundos momentos de la constante y todos los indicadores de bloque es PSD. La reducción usa la descomposición por tipos de las cuatro celdas y pruebas que generan la multiplicidad invariante. Esto es una relajación local y no demuestra una medida global ni una coloración.

**Verificado computacionalmente:** se ejecutó el comando de `BINARY.md`, `python -X utf8 conditioned.py`, y pasó el certificado de cuatro bloques y todas las comprobaciones exactas de inercia. Los conteos de matrices y rangos están en la salida del comando y no son por sí solos una prueba general: respaldan la reducción algebraica descrita en `BINARY.md`. No se obtuvo evidencia numérica aproximada ni una conjetura de existencia.

**Reproducción:** desde la raíz, instalar NumPy, compilar `reduce4.c` como indica `FOUR_BLOCKS.md`, y ejecutar `python -X utf8 three.py 16`, `python -X utf8 quadgen.py 16`, `python -X utf8 verify4.py` y `python -X utf8 conditioned.py`, con aserciones activadas y usando los artefactos generados localmente. La última orden produjo `All binary checks passed` en esta sesión.

## 21 de diciembre de 2026 · Límite de los datos monocromos para cuatro bloques

Para avanzar hacia los patrones de dos colores repetidos, consideré cuatro bloques etiquetados y su partición de igualdad de colores. Hay 15 particiones de un conjunto de cuatro etiquetas. Los momentos monocromos conocidos determinan, para cada subconjunto S de tamaño al menos dos, la probabilidad de que todos los bloques de S tengan el mismo color; además se conoce la normalización. La matriz de incidencia tiene filas para esos 11 subconjuntos y la fila de normalización, y columnas para las 15 particiones. Su rango racional es 12, por lo que su núcleo tiene dimensión 3.

**Demostrado:** los momentos monocromos hasta orden cuatro y la normalización no determinan por sí solos la ley de igualdad de colores en cuatro bloques; hay tres parámetros lineales sin fijar antes de imponer positividad y otras ecuaciones.

**Verificado computacionalmente:** el rango se obtuvo con eliminación gaussiana exacta sobre fracciones. Reproducción sin dependencias externas: `python -X utf8 moment_partition_rank.py`, que imprime `partitions=15 constraints=12 rank=12 nullity=3` y comprueba el resultado con una aserción.

**Bloqueo acotado:** no se puede deducir la extensión mixta ni una contradicción PSD solo con las estadísticas de un color de `BINARY.md`. Hace falta imponer ecuaciones de extensión para colores distintos o una condición PSD que incluya productos de indicadores de color. Esto no es un bloqueo de #835 ni evidencia contra una coloración; delimita qué dato nuevo debe añadirse a la relajación.

## 21 de diciembre de 2026 · Compatibilidad local de patrones de cuatro colores

Completé el paso siguiente para k=16: para cada tipo de cuatro bloques, busqué una ley de igualdad de colores que reproduzca los momentos monocromos de todos sus subconjuntos. Para un subconjunto S, el dato conocido es `F(S)=17·E[producto_{i en S} X_a(B_i)]`, la probabilidad de que esos bloques tengan algún color común. Los datos de pares vienen de THREE_BLOCKS.md, los de ternas de `three.py` y los de cuaternas del certificado de FOUR_BLOCKS.md.

Una partición de igualdad de cuatro etiquetas tiene 15 posibilidades. Tres parámetros `z_m` son las probabilidades conjuntas de las dos igualdades de cada emparejamiento perfecto m. Las masas quedan determinadas por `F(S)`, salvo esos tres parámetros. En concreto, la masa de una partición 2+2 es `z_m-F(1234)`; la masa de una partición 2+1+1 se obtiene de `F(ij)-F(ijk)-F(ijl)+2F(1234)-z_m`; las masas 4 y 3+1 salen directamente de los momentos de cuatro y tres etiquetas. La masa de cuatro colores distintos se fija por normalización. El programa elige `z_m` racionales dentro de las cotas de no negatividad y comprueba las 15 masas y todos los momentos de subconjunto exactamente.

**Verificado computacionalmente:** `moment_partition_feasibility.py` pasó las 107193 órbitas no degeneradas de `quad16.pkl` y 31725 representantes de extensión con pares repetidos, complementarios o adyacentes. La salida fue `FEASIBLE 107193 distinct nondegenerate orbit types and 31725 repeated/adjacent representatives; local laws only`. En los casos repetidos/complementarios usa la reducción al momento de tres bloques; en los adyacentes usa recuento monocromo cero. La enumeración de extensiones de representantes de tres bloques cubre los tipos degenerados; el conteo 31725 es de representantes recorridos, no de órbitas únicas.

**Alcance:** esto demuestra compatibilidad de las distribuciones de igualdad de colores en cada cuádrupla por separado con todos los momentos monocromos conocidos. Como q=17 permite asignar colores distintos a las partes de cualquiera de estas particiones, cada masa define una ley de colores local. No se comprobó que las elecciones para cuádruplas que comparten tres bloques coincidan, ni la compatibilidad simultánea de los 105 pares de la vía cíclica; por tanto no hay medida global ni coloración. No es evidencia numérica ni una conjetura.

**Reproducción:** usar Python 3.11+, NumPy y el compilador indicado en FOUR_BLOCKS.md. Desde la raíz ejecutar `python -X utf8 three.py 16`, `python -X utf8 quadgen.py 16`, `python -X utf8 verify4.py` y `python -X utf8 moment_partition_feasibility.py`. Se requiere conservar los artefactos locales `quad16.pkl` y `seed16.txt` entre órdenes.

## 21 de diciembre de 2026 · Extensión a una estrella de 17 bloques

Tomé un bloque A de un 32-conjunto y, para cada una de sus 16 posiciones a_i, un punto distinto b_i del complemento. Los 16 bloques `B_i=A\{a_i}∪{b_i}` tienen distancia dos entre sí; A está a distancia uno de cada B_i. Para un subconjunto fijo de r hojas, r=2,3,4, la probabilidad prescrita de que tengan algún color común se calcula exactamente como `F_2=1/15`, `F_3=1/210`, `F_4=1/2730` a partir de las tablas de pares, `three.py` y el certificado FOUR_BLOCKS.md.

Construí una distribución exchangeable de particiones de las 16 etiquetas. Se elige una de estas cuatro formas con los pesos exactos indicados y se permutan uniformemente las etiquetas dentro de sus partes:

| Tamaños de partes | Peso |
|---|---:|
| (16) | 1/37499 |
| (1,2,2,2,2,2,2,3) | 960/5357 |
| (1,1,1,1,2,2,2,2,4) | 9934/16071 |
| (1,1,1,1,1,1,1,1,1,1,1,1,1,1,2) | 22796/112497 |

Para cada forma λ, la probabilidad de que r etiquetas prefijadas caigan en la misma parte es `sum_i (λ_i)_r/(16)_r`. La mezcla suma uno y reproduce exactamente los tres valores F_r. Cada parte recibe luego un color distinto; hay a lo sumo 15 partes y q=17 colores. Se asigna a A uno de los colores que no aparece en las hojas. Por tanto A difiere de todas las B_i, como exige su distancia uno, y se obtiene una ley de colores sobre los 17 bloques que extiende simultáneamente los momentos monocromos de todas sus parejas, ternas y cuaternas.

**Verificado computacionalmente con certificado racional:** `moment_swap_clique.py` recalcula F_2,F_3,F_4 desde los datos existentes y verifica con `Fraction` las sumas y los momentos de la mezcla. También comprueba que cada forma tiene como máximo 15 partes, así que queda un color disponible para A. Imprime `All pair/triple/quadruple moments extend to the 17-block star.` Reproducción tras regenerar los artefactos de FOUR_BLOCKS.md: `python -X utf8 moment_swap_clique.py`.

**Alcance:** esto no coordina esta estrella con las otras configuraciones de bloques, ni demuestra compatibilidad de las 105 parejas de starters; no es una coloración global. No se usó relajación numérica ni queda una conjetura de existencia a partir de este cálculo.

## 21 de diciembre de 2026 · Restricción agregada para dos estrellas adyacentes

Para dos centros adyacentes A=X∪{a} y A'=X∪{b}, con |X|=15, tomo las hojas `B_i=X\{x_i}∪{a,z_i}` y `C_j=X\{x_j}∪{b,z_{π(j)}}` para una permutación π de los 15 puntos z. Si π tiene m puntos fijos, el recuento exacto de distancias entre las 225 parejas hoja-hoja es: m a distancia 1, 30−2m a distancia 2 y 195+m a distancia 3. La probabilidad requerida de color igual a distancia d es 0, 1/15 y 2/35, respectivamente.

Bajo el acoplamiento independiente de las dos leyes de estrella condicionadas a sus dos colores centrales distintos, cada hoja no central tiene probabilidad 1/15 del color del otro centro y 14/225 de cada uno de los 15 colores restantes. Así cada pareja hoja-hoja coincide con probabilidad 196/3375. Para m=1, el total requerido es `28/15+196·(2/35)=196/15`, exactamente el mismo que `225·196/3375`. Para m=0 el requerido es 92/7, una diferencia de 8/105 respecto al independiente.

**Demostrado por conteo:** las distancias se obtienen directamente de las intersecciones de los bloques descritos; las tres probabilidades de coincidencia vienen de la fórmula de pares de THREE_BLOCKS.md. **Verificado computacionalmente con fracciones:** `python -X utf8 moment_two_stars.py` reproduce ambos perfiles y las sumas exactas.

**Límite y siguiente incógnita:** igualdad de las sumas no asegura las 225 probabilidades por separado ni las tablas de ternas/cuaternas cruzadas. Para m=1 el acoplamiento independiente da el total correcto, pero asigna la misma probabilidad a cada pareja, mientras las distancias exigen tres valores distintos. Falta construir un acoplamiento de las dos leyes de estrella que redistribuya esas coincidencias y respete todos los marginales; no se ha probado que exista ni que sea imposible.

El caso m=1 separa con exactitud el trabajo pendiente: una pareja de hojas es adyacente y debe tener coincidencia cero; 28 parejas están a distancia dos y requieren 1/15; 196 están a distancia tres y requieren 2/35. La suma coincide con la independiente, pero esa independiente no da el perfil por parejas. El siguiente cálculo será un acoplamiento de las leyes de partición de las hojas (incluyendo las etiquetas de color), con estas 225 ecuaciones individuales y sus marginales de tres/cuatro bloques.

Probé acoplamientos cuya ley conjunta es invariante al permutar simultáneamente las 15 hojas no distinguidas, y que luego relacionan posiciones mediante una permutación aleatoria. En esa clase, la coincidencia depende solo de si dos posiciones quedan alineadas (probabilidad H) o no (probabilidad L); incluye el acoplamiento de una partición común de hojas. Para hacer constante la alineación dentro de cada clase geométrica, la matriz doblemente estocástica fuerza probabilidad 1/28 en cada pareja a distancia dos y 1/14 en cada pareja a distancia tres. Las dos ecuaciones de coincidencia obligan entonces `H=−4/21` y `L=8/105`.

**Demostrado:** esa familia de acoplamientos conjuntamente exchangeable es imposible porque H sería una probabilidad negativa. **Verificado exactamente:** `moment_two_stars.py` resuelve las dos ecuaciones con `Fraction` y comprueba el valor. **Límite:** no excluye acoplamientos que rompan la simetría simultánea de las hojas, permitiendo correlaciones que sigan la estructura de ciclo de las parejas a distancia dos; no es una incompatibilidad de los datos ni un bloqueo de #835.

Para dar una estructura finita a la siguiente búsqueda elegí π con un punto fijo y siete transposiciones. Entonces las 28 parejas a distancia dos forman siete submatrices completas 2×2; queda una pareja adyacente y las otras 196 parejas están a distancia tres. `moment_two_stars.py` construye los bloques y verifica las siete submatrices. Un acoplamiento que dependa de esos siete grupos puede romper la simetría descartada arriba; aún falta construirlo y revisar las marginales de ternas/cuaternas.

## 21 de diciembre de 2026 · Perfil completo de parejas entre dos estrellas

Para el caso de un punto fijo y siete transposiciones de π, construí una mezcla racional explícita de acoplamientos de las dos particiones exchangeables de 16 hojas. En cada estrella se elige la misma forma de partición de la tabla anterior, con permutación uniforme de las etiquetas. La parte que contiene la hoja central opuesta es especial; sus colores son los dos colores centrales distintos. Las demás partes usan inyecciones en los 15 colores comunes. Entre los bloques ordinarios de las dos particiones se usa una correspondencia parcial inyectiva, sin repetir color dentro de cada estrella; para un emparejamiento de h pares se necesitan 2s−h colores comunes si cada lado tiene s partes ordinarias. La receta A1 deja sin emparejar la clase de la hoja excepcional. A2, si esa clase es ordinaria, la transpone con una clase ordinaria elegida uniformemente y fija las demás; si es especial, fija todas. B no usa emparejamientos fijos: mezcla un emparejamiento parcial sin puntos fijos de tamaño mínimo admisible y la correspondencia inducida por un desarreglo fijo de los 15 colores.

El enumerador racional calcula para A1 `(H,S,O)=(61/70,0,157/2730)` y para A2 `(6028049/7874790,417134/3937395,477146/7312305)`. En B, la probabilidad de coincidencia para dos posiciones distintas puede variar entre `1420513/62998320` y `17/294`, mientras la coincidencia en la misma posición es cero. La mezcla de A1, A2 y B tiene pesos `66647040/1708679213`, `94197488/1708679213` y `1547834685/1708679213`; dentro de B, el peso del extremo de desarreglo es `664734848470375/687934197047439`. Da exactamente H=8/105 para posiciones alineadas no excepcionales y 2/35 para cualquier pareja de posiciones distintas; la pareja excepcional adyacente tiene probabilidad cero.

Cada uno de los siete grupos geométricos 2×2 se obtiene eligiendo independientemente con probabilidad 1/2 si se intercambian sus dos índices en una de las estrellas. Por ello, cada una de sus cuatro parejas tiene probabilidad de igualdad `(H+2/35)/2=1/15`. Las otras 196 parejas corresponden a índices distintos y tienen probabilidad 2/35. Junto con las marginales de cada estrella y los colores centrales distintos, esto verifica las 225 probabilidades de pareja requeridas entre estos dos centros.

**Demostrado por construcción finita:** las recetas de acoplamiento preservan marginales uniformes de cada estrella, la inyección de colores impide colisiones dentro de una estrella, y los cálculos anteriores dan el perfil de las 225 parejas. **Verificado computacionalmente con aritmética racional:** `moment_two_stars_coupling.py` enumera las ocupaciones de las cuatro hojas etiquetadas, calcula la mezcla y comprueba todas las igualdades indicadas. Reproducción: `python -X utf8 moment_two_stars_coupling.py`.

**Alcance:** esto coordina dos estrellas adyacentes a nivel de parejas. No se han comprobado las distribuciones conjuntas cruzadas de ternas o cuaternas, ni la coherencia de acoplamientos para los 105 pares de centros. No proporciona todavía una ley global ni una coloración que resuelva #835.

## 21 de diciembre de 2026 · La mezcla de parejas no extiende a triples

Audité la mezcla anterior contra los momentos exactos de THREE_BLOCKS para tres hojas: dos hojas B₁,B₂ de la primera estrella y una Cⱼ de la segunda. Hay dos geometrías no equivalentes incluso cuando j≠0. Para (B₁,B₂,C₁), los tres pares están a distancia dos y la probabilidad requerida de que los tres tengan el mismo color es 1/210. Para (B₁,B₂,C₃), las distancias son 2,3,3 y la probabilidad requerida es 22/5915.

La construcción de parejas predice, respectivamente, `298222128/59803772455` y `973181396759380512367/259145659422068256817980`; ninguno coincide con el requisito. El primer caso tiene índices superpuestos entre estrellas, por lo que la clase de partición compartida coincide necesariamente en esa hoja; el segundo usa tres índices distintos. `moment_two_stars_triples.py` cuenta exactamente las asignaciones de partes bajo A1, A2 y B, y calcula el requisito desde la tabla de tres bloques. Reproducción: `python -X utf8 moment_two_stars_triples.py`.

**Demostrado por el cálculo exacto:** la mezcla concreta de `moment_two_stars_coupling.py` no se extiende a una ley válida de tres bloques, aunque sí reproduzca las 225 marginales de parejas. **Verificado computacionalmente con fracciones:** el nuevo script comprueba ambos valores y las desigualdades. Esto descarta esa construcción específica, no la compatibilidad de las dos estrellas en general ni la existencia de una solución global. El siguiente paso es permitir acoplamientos dependientes de la geometría de cada triple, y resolver conjuntamente las restricciones de parejas y triples antes de abordar los 105 pares de centros.

La aleatorización de los siete intercambios 2×2 tampoco elimina esta discrepancia: para (B₁,B₂,C₁), C₁ se lleva a C₁ o C₂, y en ambos casos su índice coincide con uno de los dos índices izquierdos; para (B₁,B₂,C₃), C₃ se lleva a C₃ o C₄, siempre distinto de ambos. Por la invariancia de A1/A2/B bajo permutaciones de las 14 posiciones no excepcionales, cualquier correlación entre los siete bits de intercambio conserva exactamente las dos predicciones calculadas. El siguiente modelo debe romper esa invariancia en el acoplamiento mismo, condicionándolo a la estructura de grupos 2×2, y no solo aleatorizar permutaciones sobre una ley exchangeable.

## 21 de diciembre de 2026 · Agregados exactos de las ecuaciones de triple

Para reducir el sistema de ecuaciones que debe satisfacer un acoplamiento general, fijé dos hojas de la primera estrella y sumé la probabilidad de triple coincidencia sobre las 15 hojas no centrales de la segunda. Si B₁,B₂ son el mismo grupo 2×2, las 15 entradas son dos valores 1/210 y trece valores 22/5915; la suma exacta es 79/1365. Si B₁,B₃ pertenecen a grupos diferentes, hay cuatro valores 2/455 y once valores 22/5915; la suma es 346/5915. `moment_two_stars_triples.py` calcula los 30 términos desde THREE_BLOCKS y verifica las dos sumas con `Fraction`.

**Verificado computacionalmente con aritmética exacta:** `python -X utf8 moment_two_stars_triples.py` reproduce las listas completas y las sumas. Estas son ecuaciones necesarias de cualquier acoplamiento de dos estrellas que respete las tablas locales de tres bloques; junto con las 225 restricciones de parejas dan una reducción concreta para el LP condicionado a los grupos geométricos. Aún no he demostrado factibilidad o inviabilidad de ese LP más general.

Al cocientar por el grupo que permuta los siete pares de índices y permite intercambiar los dos índices dentro de cada par, las 1575 ternas no ordenadas de tipo 2-left/1-right tienen 11 órbitas; las 1575 de tipo 1-left/2-right tienen otras 11. `moment_two_stars_triples.py` enumera una representante, multiplicidad y momento triple requerido para cada órbita. Los valores que aparecen son exactamente 0, 1/210, 2/455 y 22/5915. Esta reducción por simetría da 22 ecuaciones lineales de triple, en vez de enumerar las 3150 configuraciones una a una; la factibilidad del modelo de acoplamiento que dependa de la partición sigue abierta.

El mismo verificador enumera también las seis órbitas orientadas de parejas hoja-hoja cruzadas, con multiplicidades 1,14,14,14,14,168 y requisitos 0,2/35,2/35,1/15,1/15,2/35, respectivamente. Comprueba que sus multiplicidades suman 225 y que el total requerido es 196/15. Por tanto, las restricciones inferiores del LP reducido quedan fijadas exactamente como seis ecuaciones de pareja y 22 de triple.

## 21 de diciembre de 2026 · Obstrucción a la partición idénticamente alineada

Probé la subclase en que ambas estrellas usan exactamente la misma partición aleatoria de sus 16 hojas, con el mismo índice en cada lado. La terna (B₀,B₁,C₁) requiere probabilidad de monocromía 2/455, calculada por la tabla THREE_BLOCKS. Sin embargo, en cualquier realización de esa subclase, si B₀ y B₁ tienen el mismo color, están en una clase ordinaria u o en la clase especial. En la clase especial, C₁ tiene el color del otro centro y la terna no es monocroma. En una clase ordinaria u, C₁ pertenece también a u por la alineación de índices; hacer coincidirlo con B₀ requiere emparejar u consigo mismo entre estrellas. Pero B₀ y C₀ también pertenecen a u y son adyacentes, así que ese emparejamiento está prohibido. La probabilidad producida es por tanto cero.

**Demostrado:** compartir la partición con alineación idéntica no puede satisfacer ni siquiera esa tabla local de triple. `moment_two_stars_aligned_obstruction.py` comprueba la cifra requerida y reproduce el argumento estructural con `Fraction`; comando: `python -X utf8 moment_two_stars_aligned_obstruction.py`. Esto no descarta acoplamientos que permuten las posiciones dentro de los siete grupos 2×2 ni acoplamientos con particiones distintas en las dos estrellas.

## 21 de diciembre de 2026 · Testigo racional para las dos sumas agregadas

Para cada forma de partición, el tamaño de la parte especial se distribuye con probabilidad proporcional al tamaño de la parte, porque la hoja especial es una etiqueta uniforme entre las 16. Condicionando en la forma y el tamaño de esa parte, describí un emparejamiento parcial entre clases ordinarias mediante enteros m_ab: número de aristas que emparejan una clase de tamaño a en la primera estrella con una de tamaño b en la segunda. Las restricciones de capacidad de filas/columnas garantizan que estos enteros se pueden realizar con clases distintas; exigir h≥max(0,2s−15) aristas garantiza que las 2s−h clases coloreadas que quedan usan como máximo los 15 colores comunes.

Encontré una mezcla racional de esos perfiles de emparejamiento. Para un perfil, la suma de coincidencias hoja-hoja es `Σ a*b*m_ab`; la suma de triples monocromos con dos hojas de la izquierda y una de la derecha es `Σ binom(a,2)*b*m_ab`. `moment_two_stars_aggregate.py` verifica exactamente que la mezcla reproduce 196/15 y 91/15, conserva la distribución de forma/tamaño de la clase especial y respeta las capacidades y el mínimo de aristas. La búsqueda inicial del soporte usó `scipy.optimize.linprog` con HiGHS; los pesos seleccionados se convirtieron a fracciones y el script final comprueba el testigo sin depender de un solver.

**Demostrado por testigo finito:** las dos sumas agregadas no contradicen por sí mismas un acoplamiento con partición compartida. **Verificado computacionalmente de forma exacta:** `python -X utf8 moment_two_stars_aggregate.py` imprime las dos igualdades y pasa las condiciones de matching. **Límite:** no reproduce cada una de las seis órbitas orientadas de parejas ni las 22 ecuaciones de triple por separado, así que todavía no es una ley que satisfaga todas las tablas locales del par de estrellas.

## 21 de diciembre de 2026 · Reducción por simetría de los intercambios 2×2

La prueba exploratoria de 512 columnas (cuatro esquemas de matching por los 128 subconjuntos de grupos intercambiados) repitió muchos cálculos de momentos exactos y se detuvo antes de producir un resultado; no aporta evidencia de factibilidad ni de incompatibilidad y no se conserva como verificador. Hay, sin embargo, una reducción rigurosa del número de columnas si se promedian las leyes bajo permutaciones de los siete grupos geométricos. Estas permutaciones actúan transitivamente sobre los patrones binarios de intercambio con el mismo peso de Hamming. Como los 28 objetivos son invariantes bajo esa acción y los cuatro esquemas de matching dependen de la igualdad de clases, no de los nombres de los grupos, basta considerar ocho órbitas de máscaras, una por peso 0,…,7. La relajación simetrizada tendría como máximo 4×8=32 columnas.

**Demostrado por simetría finita:** la reducción de 128 máscaras a ocho órbitas preserva cualquier testigo factible de la familia simetrizada, promediándolo sobre S₇, y preserva los momentos objetivo invariantes. **No verificado:** no se calcularon aún los 28 momentos de esas 32 columnas ni se resolvió el LP. Esto tampoco cubre acoplamientos generales de particiones distintas, ni demuestra compatibilidad de los 105 pares de centros. Comando de reproducción de la evidencia previa, que confirma solo los objetivos de órbita: `python -X utf8 moment_two_stars_triples.py`.

## 21 de diciembre de 2026 · Certificado de separación para 32 columnas

Implementé la reducción anterior en `moment_two_stars_symmetric_lp.py`. Cada ley candidata usa una forma de partición de `moment_two_stars_coupling.SHAPES`, comparte esa partición etiquetada entre ambas estrellas, combina una de cuatro reglas de emparejamiento de clases ordinarias (A1, A2, desarreglo parcial mínimo B, o desarreglo de colores B completo) y elige uniformemente una máscara entre las que intercambian h grupos, para algún h=0,…,7. Las reglas distinguen la parte especial y la parte que contiene el índice excepcional 0. La enumeración calcula exactamente, con fracciones, los seis momentos de parejas cruzadas y las 22 órbitas de triples.

HiGHS sugirió que el LP es inviable. Después racionalicé un separador dual y lo fijé en el script; la reproducción ya no depende de SciPy ni NumPy. `python -X utf8 moment_two_stars_symmetric_lp.py` enumera las 32 columnas y verifica que el producto del vector dual racional por (columna−objetivo) es estrictamente positivo en cada columna. El margen mínimo exacto es `4593102613718665608423/416453045705781050886920`. Por convexidad, ningún promedio de estas 32 columnas puede dar el vector objetivo.

**Demostrado por certificado finito:** la familia descrita de partición compartida y cuatro reglas de matching no satisface simultáneamente los 28 momentos cruzados. **Verificado computacionalmente con aritmética exacta:** el comando anterior recalcula columnas, metas y margen sin dependencias externas. **Alcance:** no se excluyen particiones distintas en las dos estrellas, reglas de matching más generales ni acoplamientos no invariantes de esta forma; por ello no hay contradicción para el problema completo, y sigue sin resolverse la compatibilidad de los 105 pares.

## 21 de diciembre de 2026 · Separador para permutaciones de los siete grupos

Amplié las permutaciones relativas permitidas: la partición de la estrella derecha puede reetiquetar los siete grupos geométricos mediante cualquier clase de conjugación de S₇, además de un patrón de intercambios internos. Esto produce particiones etiquetadas distintas en las dos estrellas y conserva la marginal de una estrella, porque cada transformación es una permutación de las 14 posiciones no excepcionales que fija el índice 0. Para cada uno de los 15 tipos de ciclo, cada uno de los ocho pesos de máscara interna y cada una de las cuatro reglas de matching ordinario, `moment_two_stars_group_permutation_lp.py` calcula una columna: 480 columnas y las mismas 28 metas exactas.

**Demostrado por certificado finito:** el vector dual con entradas `−1, 0, 1` del script da producto mínimo `59/17745` con (columna−objetivo) en las 480 columnas. Todo promedio convexo conserva ese producto estrictamente positivo, así que esta familia ampliada tampoco puede satisfacer a la vez las seis ecuaciones de pareja y las 22 de triple. **Verificado computacionalmente con fracciones:** `python -X utf8 moment_two_stars_group_permutation_lp.py` enumera las 5040 permutaciones, comprueba los 15 tipos de ciclo, calcula todas las columnas y verifica exactamente el margen indicado, sin dependencias externas.

**Alcance:** sigue siendo una obstrucción de familia. Las particiones se relacionan por permutaciones que preservan los siete pares como grupos; no se cubren permutaciones arbitrarias de las 14 posiciones, particiones de formas distintas acopladas de modo general ni reglas de matching fuera de A1/A2/Bmín/Bcompleto. Por tanto no se concluye incompatibilidad general de dos estrellas ni de los 105 pares.

## 21 de diciembre de 2026 · Permutaciones conjugación-invariantes de 14 posiciones

Quité la restricción de preservar los siete grupos. Para cada uno de los 135 tipos de ciclo de S₁₄, `moment_two_stars_s14_cycle_lp.py` toma una permutación representativa y calcula exactamente la ley de imágenes de uno o dos índices bajo una conjugación uniforme. El índice excepcional 0 queda fijo y la permutación de las otras 14 posiciones puede ser arbitraria. Se cruzan las 135 clases con las cuatro reglas de matching de clases ordinarias, dando 540 columnas para las seis órbitas de parejas y 22 de triples.

**Demostrado por certificado finito:** un vector dual racional separa las 540 columnas del objetivo con margen mínimo `54718539102551150429/3483725755403105437680`. Por tanto, ninguna mezcla conjugación-invariante de esas permutaciones, junto con las cuatro reglas de matching enumeradas, satisface las 28 metas. **Verificado computacionalmente con aritmética exacta:** `python -X utf8 moment_two_stars_s14_cycle_lp.py` enumera las 135 particiones de 14, calcula las distribuciones de imágenes y verifica el margen con `Fraction`; no requiere SciPy ni NumPy.

**Alcance:** esta búsqueda permite cada permutación de las 14 posiciones como elemento de soporte, pero solo mezclas invariantes por conjugación; además conserva una partición base común y usa las cuatro reglas de matching fijadas. No cubre distribuciones de permutaciones dependientes de la geometría, particiones de formas distintas acopladas con más libertad ni reglas de matching generales. No es una incompatibilidad global de dos estrellas ni una resolución de los 105 pares.

## 21 de diciembre de 2026 · Matching parcial uniforme dependiente de la forma

Amplié las reglas de matching sin fijar A1/A2/B. Para cada forma de partición, tipo de ciclo relativo en S₁₄ y tamaño admisible h, se toma uniformemente una correspondencia parcial de h clases ordinarias entre estrellas, prohibiendo emparejar entre sí las dos clases excepcionales cuando son ordinarias (esa coincidencia violaría la desigualdad de las hojas adyacentes de índice 0). Si hay s clases ordinarias, la cota `h ≥ max(0, 2s−15)` asegura que las 2s−h clases coloreadas pueden usar como máximo los 15 colores comunes. El verificador calcula las probabilidades de inclusión de cada arista por conteo exacto de matchings bipartitos, comprueba los grados ≤1 y el tamaño esperado h, y deja que la mezcla dependa de la forma.

El LP tiene 2.565 columnas, 28 momentos cruzados y cuatro restricciones adicionales que fijan las masas exactas de las cuatro formas de partición. **Demostrado por certificado finito:** un separador dual racional tiene margen mínimo `611064261207792010951344947066396888699/23526032997816586782104265371050721761425` frente a todas las columnas. **Verificado computacionalmente con fracciones:** `python -X utf8 moment_two_stars_partial_matching_lp.py` construye los momentos, valida las fórmulas de matching y verifica el separador sin SciPy ni NumPy.

**Alcance:** la forma izquierda y derecha sigue siendo la misma; las permutaciones relativas se mezclan uniformemente dentro de cada tipo de ciclo de S₁₄; y, dado forma/tipo/h, el matching de clases es uniforme entre todos los matchings parciales permitidos. No se cubren acoplamientos dependientes de la geometría a nivel de cada permutación ni formas distintas entre estrellas. No es una obstrucción general para los 105 pares.

## 21 de diciembre de 2026 · Matchings parciales diagonales y sin diagonales

Amplié el test anterior con una segunda ley de matching para cada forma, tipo de ciclo y tamaño h. La primera elige uniformemente entre los matchings parciales que solo excluyen la arista entre las clases excepcionales. La segunda elige uniformemente entre matchings parciales sin ninguna arista diagonal de slots. Para s clases ordinarias, la simetría da probabilidad de inclusión `h/(s(s−1))` a cada arista no diagonal; los grados son `h/s≤1`, y hay matchings de todo tamaño 0≤h≤s cuando s≥2. Ambas leyes usan como máximo `2s−h≤15` colores comunes.

**Demostrado por certificado finito:** al permitir cualquiera de esas dos leyes, junto con mezclas dependientes de forma, tipo de ciclo S₁₄ y h, el separador racional sigue siendo estrictamente positivo en las 5.130 columnas; el margen mínimo es `72654093504910624562534280832539831027299/2899469626912516892830273814238477486411300`. **Verificado computacionalmente con fracciones:** `python -X utf8 moment_two_stars_partial_matching_lp.py` construye los momentos y comprueba el margen exacto sin SciPy ni NumPy.

**Alcance:** el matching todavía se promedia uniformemente dentro de una de dos leyes, así que no puede depender de la geometría concreta de las hojas o del representante de permutación. Tampoco se acoplan formas distintas. Esto no resuelve la compatibilidad completa.

## 21 de diciembre de 2026 · Matching geométrico exacto para una permutación relativa

Permití que la ley del matching parcial dependiera de cada órbita de la partición etiquetada bajo el grupo que permuta los siete pares geométricos y permite invertir cada par. Fijé como permutación relativa la inversión simultánea de los siete pares. `moment_two_stars_partition_orbits.py` enumera las 1.592 órbitas de las cuatro formas de partición y verifica que sus tamaños suman exactamente los conteos multinomiales de cada forma. Para cada órbita, `moment_two_stars_geometric_matching_lp.py` calcula por programación dinámica racional el máximo y mínimo del funcional separador sobre todos los matchings parciales permitidos, incluyendo la cota inferior de tamaño necesaria para colorear las clases con 15 colores comunes. La integralidad del poliedro de matching bipartito permite interpretar matrices fraccionarias factibles como mezclas de matchings.

**Demostrado por certificado finito:** para esta geometría relativa concreta, el intervalo exacto del funcional en toda la familia de matchings dependientes de órbita es `[0,0]`, mientras que el vector objetivo de momentos da `4/455`. El separador es `(-1,0,0,0,0,0,-1,0,1,0,0,0,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,0,0)`. **Verificado computacionalmente con aritmética exacta:** `python -X utf8 moment_two_stars_geometric_matching_lp.py` enumera las órbitas y reproduce el intervalo y la brecha. **Límite:** esto excluye solo la inversión de los siete pares dentro de esta familia de acoplamientos; no excluye otras permutaciones relativas, otros acoplamientos de formas ni demuestra incompatibilidad de los 105 pares. No hay conclusión global nueva ni resolución de #835.

## 21 de diciembre de 2026 · Control con una sola inversión de par

Generalicé el verificador para aceptar una máscara de intercambios relativa como argumento. Con solo el primer par invertido (`python -X utf8 moment_two_stars_geometric_matching_lp.py 0x01`), el intervalo exacto de soporte es `[0,5168458/241306065]`. Con dos pares invertidos (`python -X utf8 moment_two_stars_geometric_matching_lp.py 0x03`), es `[0,19868/1462461]`. En ambos casos el valor objetivo `4/455` cae dentro, así que este funcional no separa esas geometrías. **Verificado computacionalmente con fracciones:** ambas corridas calculan exactamente sus extremos sobre las mismas 1.592 órbitas. **Alcance:** esto no es una construcción factible ni una prueba de compatibilidad; solo identifica que el separador obtenido sirve para la inversión total y falla en estas máscaras de pesos uno y dos.

## 21 de diciembre de 2026 · Máscaras relativas: reducción por peso refutada

Al ampliar las corridas a máscaras no prefijo, quedó refutada la reducción inicial por peso de Hamming: `0x07` y `0x15` tienen ambas peso 3, pero dan intervalos distintos. `python -X utf8 moment_two_stars_geometric_matching_lp.py 0x07` da `[0,0]`, mientras `python -X utf8 moment_two_stars_geometric_matching_lp.py 0x15` da `[0,569858/26811785]`. Por tanto, no es correcto inferir el resultado de las 128 máscaras a partir de las ocho máscaras prefijo. La familia con una matriz de matching fija por órbita no tiene la invariancia que requeriría esa inferencia.

Otros resultados exactos ya reproducidos son: `0x00` → `[0,2168403/26811785]`; `0x01` → `[0,5168458/241306065]`; `0x02` → `[0,35923/487487]`; `0x03` → `[0,19868/1462461]`; `0x04` → `[0,19475891/241306065]`; `0x05` → `[0,569858/26811785]`; y `0x06` → `[0,1145723/16087071]`. En cada caso el funcional es exacto y el objetivo es `4/455`; los intervalos que lo contienen no son testigos de factibilidad. El caso `0x07` y las máscaras prefijo `0x0f`, `0x1f`, `0x3f`, `0x7f` dan `[0,0]`, pero la evidencia actual no justifica extender esa separación a otras máscaras.

**Verificado computacionalmente:** cada intervalo citado se reproduce con el argumento hexadecimal indicado a `moment_two_stars_geometric_matching_lp.py`, sobre las 1.592 órbitas y con DP racional. **Corrección metodológica:** solo puede concluirse sobre una máscara ejecutada o sobre una clase de máscaras cuya equivalencia se haya probado para esta familia concreta. El barrido exhaustivo de las 128 máscaras sigue abierto; aun completándolo, las obstrucciones de esta relajación no decidirían por sí solas la compatibilidad global de los 105 pares.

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

## 21 de diciembre de 2026 · Grado por vértice y ramificación por grupo (carril A)

Se calibraron dos de los tres refuerzos anteriores y ambos miden
peor; es evidencia de benchmark, no demostración sobre
factorizaciones. (1) Restricciones redundantes de grado por vértice:
en toda tabla hay 8 ternas por el vértice 0 y 7 por cada vértice no
nulo (demostrado por conteo de aristas incidentes y verificado en
las 105 tablas de individual.json; candidatas uniformes 104/79 por
par). Codificadas con contadores Sinz at-most-k (validados
exhaustivamente para n≤7), un par pasa de 456 variables/9.683
cláusulas a 10.016/30.034 y CaDiCaL en configuración plain tarda
41,9 s y 309.007 conflictos frente a 3,3 s sin ellas; en el caso
seis no hay veredicto dentro del límite. Codificación Sinz
descartada; las identidades de grado quedan disponibles para una
codificación más barata o para descomposición. (2) Ramificación por
grupo/columna tipo DLX dentro del CDCL local (`--groups`): con
minimización de aprendidas, el par pasa de 13.559 conflictos/0,86 s
(defecto VSIDS reproducido en la misma corrida) a 572.873
conflictos/62,3 s; ambos modelos reverificados desde las
definiciones. Regla de ramificación descartada. Queda la tercera
vía: descomposición, enumerar las tablas de unos pocos pares con un
índice común (unas 500 por par en el witness, como en la exclusión
de los seis pares) y combinar elecciones disjuntas, generalizado del
witness a un starter central con varios vecinos, antes de cualquier
corrida any-starter. Ningún timeout demuestra nada. Detalle en
PAIRS.md.

## 2026-12-21 · Carril A: central+6 vecinos, segunda tupla excluida

Enumerar todas las tablas de un par con `enumerate.c` compilado
`-march=native` cuesta 45,8 s (770.821.333 nodos) y reproduce las 452
tablas conocidas del par witness (0,1), reverificadas desde las
definiciones. Con eso, la descomposición central+vecinos se ejecutó
sobre una tupla nueva: starter central 0 con vecinos greedy disjuntos
218, 472, 773, 1082, 1332, 1624 (distinta de la del witness y no
equivalente por multiplicadores). Tablas por par: 492, 468, 447, 474,
488, 493; elecciones compatibles al añadir vecinos por tamaño de
familia: 447, 15341, 32764, 3454, 14, 0. Recuento independiente por
uniones disjuntas sucesivas reprodujo todos los prefijos. Verificado
computacionalmente para esta tupla; no demuestra que toda tupla
central+6 sea incompatible ni descarta acciones de orden 17 en
general. Siguiente: muestrear más tuplas (~3,2 min por tupla en
paralelo) antes de buscar una prueba por conteo. Detalle y
reproducción en PAIRS.md (`central_neighbors.py`).

Análisis del bloqueo en esa tupla (mismas tablas enumeradas, sin
enumeración nueva): cada subconjunto de cinco de los seis vecinos
admite elecciones compatibles —19, 11, 18, 16, 18 y 14 según el vecino
omitido— y ninguna se extiende al sexto: la intersección mínima entre
la unión de cinco tablas compatibles (200 ternas) y cualquier tabla
del vecino restante es de 3 a 7 ternas, nunca 0–2. El colapso 5→6 es
simétrico en los seis vecinos, no un artefacto del orden de
combinación, y el margen de bloqueo es de al menos tres ternas.
Verificado computacionalmente para esta tupla; sigue sin demostrar
que toda tupla central+6 sea incompatible.

Tercera tupla central+6 muestreada el mismo día con semilla fija
(`central_neighbors.py seed835`: mezcla de índices con
`random.Random(835)` y greedy de starters disjuntos): central 1121,
vecinos 2283, 926, 3592, 2877, 1341, 3176, no equivalente a greedy0
por multiplicadores. Tablas por par: 491, 531, 433, 487, 447, 464
(742–798 millones de nodos cada uno), reverificadas desde las
definiciones. Elecciones compatibles por prefijo: 433, 14151, 29253,
3186, 9, 0. Recuento independiente con máscaras de 680 bits: 0
elecciones para los seis vecinos; cada subconjunto de cinco admite
8–20 elecciones y la intersección mínima con el sexto es de 2–7
ternas (una sola elección llega a 2; el resto ≥3). Tres tuplas
muestreadas (witness, greedy0, seed835) fallan con perfiles casi
idénticos. Verificado computacionalmente para estas tuplas; no
demuestra que toda tupla central+6 sea incompatible ni descarta
orden 17 en general. Siguiente: más semillas para estimar si el
fallo es universal o buscar una prueba por conteo/momentos del
bloqueo 5→6.

## 21 de diciembre de 2026 · Corrección del orden de composición en máscaras

Una auditoría del barrido encontró que `moment_two_stars_geometric_matching_lp.py` aplicaba la máscara de inversión después de la acción aleatoria del grupo. Eso no modelaba una permutación relativa fija en las posiciones geométricas y produjo intervalos incorrectos para las máscaras `0x01`–`0x06` y `0x15`. Se corrigió el orden: primero se aplica la inversión fija a los índices físicos del lado derecho y después una única acción aleatoria común a ambos lados.

**Verificado computacionalmente con fracciones:** las corridas `python -S -X utf8 moment_two_stars_geometric_matching_lp.py MASK` reproducen para representantes de peso 0 a 7: `0x00` → `[0,2168403/26811785]`; `0x01`, `0x03`, `0x07`, `0x0f`, `0x1f`, `0x3f` y `0x7f` → `[0,0]`. También se ejecutó el no prefijo `0x15` (peso 3), que da `[0,0]`, igual que `0x07`. Cada ejecución enumera las 1.592 órbitas y verifica el objetivo del funcional `4/455`.

La conjugación por permutaciones de los siete pares lleva una máscara a cualquier otra del mismo peso; el objetivo por órbitas y la familia de matchings por órbita se transportan bajo esa acción. Por ello, para **esta familia concreta** basta un representante por peso. La versión anterior de este apartado que afirmaba que `0x07` y `0x15` daban intervalos distintos queda reemplazada por esta corrección.

**Alcance:** para cada geometría de peso positivo, el separador excluye la familia de matchings fraccionarios dependientes de la órbita de partición especificada por el script. Para `0x00`, el intervalo contiene el objetivo y no acredita factibilidad. No se cubren acoplamientos generales de formas ni se decide la compatibilidad completa de los 105 pares; #835 sigue abierto.

## 21 de diciembre de 2026 · Extensiones de coherencia local a cinco, seis y siete bloques

`moment_five_block_consistency.py` fija bloques `A,B` adyacentes y deja que `C` sea cualquier otro vecino de `A`. Bajo las permutaciones que fijan `A,B`, hay tres órbitas posibles para `C`. Para cada tipo de `C`, elige dos hojas distintas entre los vecinos de `B`, excluyendo `A` y `C`: 254 hojas para los dos primeros tipos y 255 para el tercero, lo que da `2*C(254,2)+C(255,2)=96647` pares no ordenados. Al fijar `A,B,C`, las permutaciones de los puntos restantes reducen esos pares a 16, 16 y 41 órbitas. Se comprueban los 257 centros posibles de una estrella que contenga `A`: 52 de las 73 órbitas caben en alguna estrella y las 21 restantes son del tercer tipo de `C`.

**Verificado computacionalmente con aritmética exacta:** cada una de las 21 órbitas de cinco bloques fuera de estrella tiene una ley racional no negativa sobre las 52 particiones de sus etiquetas, que satisface las 75 masas de las cinco caras de cuatro bloques. El soporte va de 5 a 9 y el denominador máximo es 5915. Las clases dentro de una estrella se cubren con la ley conjunta exacta de 17 bloques de `moment_swap_clique.py`, que reproduce los momentos monocromos hasta orden cuatro.

La búsqueda de seis bloques fija `A,B,C` y elige tres hojas distintas entre los vecinos de `B`, excluyendo `A,C`. Enumera `2*C(254,3)+C(255,3)=8129143` ternas. La clasificación por permutaciones de puntos da 56, 56 y 177 órbitas para los tres tipos de `C`, 289 en total. De ellas, 144 están contenidas en una estrella y quedan cubiertas por el mismo testigo de 17 bloques. Las otras 145 tienen una ley racional exacta sobre las 203 particiones de seis etiquetas, que satisface las 225 masas de sus 15 caras de cuatro bloques. El soporte va de 4 a 20 y el denominador máximo es 212940; no apareció incompatibilidad en esta familia.

**Extensión dirigida a siete bloques:** para cada una de las 145 órbitas de seis bloques fuera de estrella se añadió la primera hoja no repetida de la lista de vecinos de `B`. Las 145 configuraciones resultantes tienen leyes racionales no negativas sobre las 877 particiones de siete etiquetas, con las 525 masas de las 35 caras verificadas exactamente. El soporte va de 7 a 27 y el denominador máximo es 212940. No se recorren todas las séptimas hojas.

**Reproducción:** con `quad16.pkl`, `reduce4.dll` y `seed16.txt` preparados según `FOUR_BLOCKS.md`, y Python con NumPy y SciPy, ejecutar `python -X utf8 moment_five_block_consistency.py`. El programa verifica primero el testigo de estrella; después imprime 96647 pares de hojas, 73 órbitas de cinco bloques, 8129143 ternas de hojas, 289 órbitas de seis bloques, 145 extensiones exactas fuera de estrella a seis bloques y 145 extensiones dirigidas a siete bloques. HiGHS solo propone candidatos; las masas finales se comprueban con `Fraction`.

**Alcance:** se completa esta familia condicionada de cinco y seis bloques y una extensión determinista de cada órbita fuera de estrella a siete bloques. No se cubren otras familias de configuraciones ni se construye una coloración de los 105 pares; el problema #835 sigue abierto.

## 2026-12-21 · Exhaustive seven-block local consistency (lane B)

The previous seven-block stage extended one selected seventh leaf from each of the 145 six-block orbits outside the 17-block star. This update enumerates every unordered set of four distinct leaves for the three possible types of the third block C. The raw count is `2*C(254,4)+C(255,4)=510786507`. Stabilizer reduction gives 194, 194 and 706 orbit representatives (1094 total); orbit-size sums are checked against each raw family count. Of these, 432 representatives fit in a 17-block star and use its exact joint law. For each of the other 662 representatives, a rational nonnegative law over the 877 partitions of seven labels was found, and all 525 four-face masses were checked exactly with fractions. Supports range from 7 to 41; the largest denominator is 212940. No incompatible local seven-block configuration was found in this family.

**Demonstrated:** the orbit reduction formula and rational equality checks are executable assertions in the enumerator; the star law itself is an exact rational witness. **Computationally verified:** the complete finite enumeration and all 662 exact laws, by the command below. HiGHS supplies candidate points only; the accepted laws are checked with `Fraction`. **Numerical evidence:** none is used as a final feasibility claim. **Conjecture:** these local extensions do not imply global compatibility of the 105 pairs.

**Reproduction:** from the repository root, with `quad16.pkl`, `reduce4.dll`, `seed16.txt`, NumPy and SciPy available as documented in `FOUR_BLOCKS.md`, run `python -X utf8 moment_five_block_consistency.py`. The seven-block LP uses sparse matrix assembly; exact post-checks remain unchanged. The full command also rechecks the previously documented five- and six-block families. It completed with `leaf_quadruples=510786507`, `seven_block_orbits=1094`, `contained_in_17_star=432`, `outside_star=662`, `feasible_exact=662`, `infeasible_exact=0`, support `(7,41)`, maximum denominator `212940`.

**Scope:** this closes only the seven-block local family with fixed adjacent A,B, third block C a neighbour of A, and four distinct leaves neighbours of B. It does not check all seven-block configurations, larger families, or simultaneous compatibility of all 105 pairs. Problem #835 remains open.

La representación dispersa de las 525 ecuaciones de siete bloques se reprodujo además en una segunda corrida completa tras el cambio: el comando terminó con código 0 y devolvió los mismos 1.094/432/662 y 662 leyes exactas; la verificación racional ahora recorre solo las entradas que pertenecen a cada cara. Esto valida que la optimización conserva el resultado. No se afirma una cota de tiempo de reproducción nueva.

## 2026-12-21 · Reducción de órbitas de seis bloques

Se cambió `six_block_configurations` para construir representantes en un grafo bipartito reducido con hasta tres extremos libres por lado, en lugar de recorrer las 8.129.143 ternas completas. Para cada representante se calcula el tamaño de su órbita con inyecciones de etiquetas libres divididas por el grupo de automorfismos del grafo etiquetado, y se exige que las sumas sean `C(254,3)`, `C(254,3)` y `C(255,3)`. La comprobación de componente reprodujo 56, 56 y 177 representantes (289 en total) y pasó los tres asertos de suma de órbitas.

**Reproducción de esta comprobación de componente:** `python -X utf8 -c "import moment_five_block_consistency as m; b=sum(1<<p for p in range(16)); cs=list(m.six_block_configurations(b)); print(len(cs), [sum(1 for x in cs if x[0]==i) for i in (1,2,3)])"`. Resultado final: `289 [56, 56, 177]`, código de salida 0. La importación también ejecuta los chequeos indicados por el módulo.

**Estado:** verificado computacionalmente para el generador y el recuento de órbitas. La reproducción integral de `python -X utf8 moment_five_block_consistency.py` se inició después de este cambio y fue detenida antes de llegar al resumen, así que no se afirma que la suite completa se haya vuelto a ejecutar con la nueva reducción. La corrida integral previa del commit `86a0d4f` sí pasó con la enumeración anterior de seis bloques y con las 662 comprobaciones dispersas exactas de siete bloques. No se cambia el resultado matemático ni se afirma compatibilidad global de los 105 pares.

## 2026-12-23 · Extensión simultánea de las 15 particiones

MIXED.md cubre todas las estrellas para cuatro posiciones con los 17 colores, mediante inversión de los sucesos de igualdad. El ensayo por tipo no imponía las ecuaciones entre tipos. Se verificaron en un árbol separado las 2284373 ecuaciones mixtas con 306545 incógnitas reconstruidas desde 121 valores. Mínimo 846694288, máximo normalizado 1977487099/56261124504000. La revisión adversarial de IA comprobó el argumento y el código, sin repetir la ejecución completa. Se precisó el alcance de la divisibilidad. No se ha construido una coloración global ni descartado el caso k=16.

Reproducción con los prerrequisitos de FOUR_BLOCKS.md y BINARY.md, seguida de python mixed.py 16 y python verify_mixed.py. El siguiente paso es comprobar covarianzas de indicadores de colores distintos al condicionar en dos colores fijados. Si falla la semilla, separar su fallo de una contradicción para todos los parámetros.
