# ErdÅ‘s 835 Â· 2026-12-20

Enunciado, referencias y prueba en README.md. CatÃ¡logo consultado en https://github.com/teorth/erdosproblems/blob/main/data/problems.yaml y https://erdosproblemaday.com/problem/835. El informe https://erdosproblemaday.com/report/835 describe la barrera LS(4,5,21). La contribuciÃ³n https://erdosproblemaday.com/submission/6ww239 trata recuentos distintos.

Resultado parcial para k=16 enviado con cÃ³digo a erdosproblemaday.com/submit como Aleznox, recepciÃ³n qeqmx9. RevisiÃ³n externa y novedad pendientes. Repositorio pÃºblico creado en https://github.com/Aleznox/erdos-835. La prueba y el cÃ³digo se remitieron Ã­ntegros por formulario antes de crear el repositorio.

La hipÃ³tesis inicial de que la acciÃ³n libre del nÃºcleo implicaba orden divisor de 16 tenÃ­a una laguna (solo implica divisor de 32). El revisor propuso usar las nueve aristas fijas, que excluyen todo nÃºcleo no trivial. RevisÃ³ tambiÃ©n Sylow y el doble conteo sin objeciones. python check.py reproduce la tabla, tras corregir una comparaciÃ³n sensible al orden. No se ha demostrado existencia ni imposibilidad general.

Siguiente paso matemÃ¡tico: para el ciclo de orden 17 fijar 14 de los 15 puntos fijos y enumerar las factorizaciones en emparejamientos de K18 compatibles con la rotaciÃ³n simultÃ¡nea de colores. Exigir compatibilidad entre los 15 nÃºcleos de tamaÃ±o 14 por las extensiones de cada intersecciÃ³n de tamaÃ±o 13. Incluso excluir esta simetrÃ­a dejarÃ­a abierto el caso asimÃ©trico.


## Experimento de orden 17

Supongamos que existe una simetrÃ­a de orden 17. Por el teorema del README fija un conjunto F de 15 puntos y rota los otros 17 y los colores. Identificamos ambos ciclos con los residuos mÃ³dulo 17 de forma que sumar 1 sea la simetrÃ­a y F unido al punto 0 tenga color 0.

Para cada x de F, quitamos x y aÃ±adimos dos puntos del ciclo. Las parejas de color 0 forman un emparejamiento perfecto de los residuos no nulos. En efecto, cada estrella de extensiones de F menos x con un punto u del ciclo contiene exactamente una extensiÃ³n de color 0. Si u es cero se completa con x. En los demÃ¡s casos se completa con otro residuo. Cada distancia circular de 1 a 8 aparece una vez porque cada Ã³rbita por traslaciÃ³n contiene un solo representante de color 0. Los 15 emparejamientos particionan las 120 aristas entre residuos no nulos por la condiciÃ³n arcoÃ­ris en F unido a cada pareja.

Al quitar x e y, las ternas de color 0 deben cubrir una vez cada pareja de los 17 residuos salvo las aristas de esos dos emparejamientos. Esto se deduce extendiendo F sin x ni y unido a cada pareja. Las otras dos extensiones posibles reponen x o y. AdemÃ¡s las ternas deben representar las 40 Ã³rbitas por traslaciÃ³n.

witness.json contiene los 15 emparejamientos y 40 ternas para el primer par de Ã­ndices (0,1). Los Ã­ndices de F y los residuos pertenecen a conjuntos distintos. El revisor comprobÃ³ ademÃ¡s los 161 bloques por color de esta restricciÃ³n. Ejecutar python verify.py para comprobar el certificado sin dependencias. Para repetir la bÃºsqueda, instalar python-sat==1.9.dev27 y ejecutar python layers.py con Python 3.13. El programa enumera 3857 emparejamientos candidatos, usa cobertura exacta y escribe regenerated.json. Una selecciÃ³n distinta de emparejamientos podrÃ­a no extenderse. NingÃºn fallo de bÃºsqueda demuestra imposibilidad.

Este testigo muestra que las condiciones locales anteriores son compatibles para un par. Se interrumpiÃ³ la bÃºsqueda exploratoria para pares adicionales sin deducir nada del tiempo transcurrido. El siguiente paso es exigir que, para cada terna, los pares de Ã­ndices que la utilizan sean disjuntos y cubran exactamente los Ã­ndices cuyo emparejamiento no contiene ninguna arista de la terna. Son 105 pares que deben coordinarse antes de tratar la cuarta capa.
## ActualizaciÃ³n del 20 de diciembre de 2026

**Resultado de los 105 pares.** PAIRS.md y audit.py distinguen posibilidad individual y simultÃ¡nea. individual.json verifica los 105 por separado. Su combinaciÃ³n presenta 2931 incidencias sobrantes. El primer intento con SAT agotÃ³ 30000 conflictos con la tabla inicial fija y otros 30000 sin ella, sin decidir. La relajaciÃ³n dio residuos inferiores a 5Â·10^âˆ’13, Ãºnicamente evidencia numÃ©rica. La bÃºsqueda exhaustiva posterior resuelve la cuestiÃ³n para estos emparejamientos. Aun dejando libres todas las tablas de ternas, es imposible satisfacer los seis pares (0,y), y entre 1 y 6. Se reprodujo el cÃ¡lculo completo en una carpeta limpia. El revisor comprobÃ³ por separado las 2917 tablas generadas y las combinaciones, sin repetir la generaciÃ³n exhaustiva.

**Resultado general.** INVOLUTIONS.md demuestra la identidad de las transversales para cualquier emparejamiento y excluye las involuciones si k es mÃºltiplo de cuatro. Para k=16 el orden del grupo divide 15, 17 o 21. La vÃ­a anterior que enumeraba configuraciones diÃ©dricas se detuvo tras 74 de 140 representantes porque el argumento general ya las excluye. No se usÃ³ esa enumeraciÃ³n parcial como prueba. El revisor comprobÃ³ la deducciÃ³n algebraica y el argumento de grupos.

**LÃ­mite y siguiente paso.** No se ha descartado una soluciÃ³n asimÃ©trica ni se han cubierto los demÃ¡s k. Para la vÃ­a cÃ­clica de orden 17, starter_count.py cuenta 4457408 pares no ordenados de emparejamientos disjuntos, en 278658 Ã³rbitas por multiplicadores. Son posibles entradas del cÃ¡lculo, sin garantÃ­a de que se extiendan a particiones. La siguiente reducciÃ³n consiste en buscar restricciones para un emparejamiento central y todos sus vecinos, antes de enumerar tablas para cada Ã³rbita. En paralelo conviene aplicar la identidad de transversales a distintas particiones sin suponer simetrÃ­a.
