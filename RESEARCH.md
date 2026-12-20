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
