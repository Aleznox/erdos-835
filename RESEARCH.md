# Erdős 835 · 2026-12-20

Enunciado, referencias y prueba en README.md. Catálogo consultado en https://github.com/teorth/erdosproblems/blob/main/data/problems.yaml y https://erdosproblemaday.com/problem/835. El informe https://erdosproblemaday.com/report/835 describe la barrera LS(4,5,21). La contribución https://erdosproblemaday.com/submission/6ww239 trata recuentos distintos.

Resultado parcial para k=16 enviado con código a erdosproblemaday.com/submit como Aleznox, recepción qeqmx9. Revisión externa y novedad pendientes. Repositorio público creado en https://github.com/Aleznox/erdos-835. La prueba y el código se remitieron íntegros por formulario antes de crear el repositorio.

La hipótesis inicial de que la acción libre del núcleo implicaba orden divisor de 16 tenía una laguna (solo implica divisor de 32). El revisor propuso usar las nueve aristas fijas, que excluyen todo núcleo no trivial. Revisó también Sylow y el doble conteo sin objeciones. python check.py reproduce la tabla, tras corregir una comparación sensible al orden. No se ha demostrado existencia ni imposibilidad general.

Siguiente paso matemático: para el ciclo de orden 17 fijar 14 de los 15 puntos fijos y enumerar las factorizaciones en emparejamientos de K18 compatibles con la rotación simultánea de colores. Exigir compatibilidad entre los 15 núcleos de tamaño 14 por las extensiones de cada intersección de tamaño 13. Incluso excluir esta simetría dejaría abierto el caso asimétrico.

