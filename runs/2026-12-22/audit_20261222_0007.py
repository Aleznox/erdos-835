"""Auditoria aritmetica propia (sin codigo del repo) de cifras ya registradas.

Fuentes de las cifras: checkpoint 23:37 y 23:57 CET del 2026-12-21 y
cuerpo del PR #3 / merge 684931f leidos en GitHub el 2026-12-22.
Solo comprueba consistencia interna; no reverifica las busquedas.
"""
import json

checks = {}

# Carril B: particion de orbitas en estrella / fuera, y factibles exactos
for name, total, star, outside, feasible in [
    ("cinco_bloques", 73, 52, 21, 21),
    ("seis_bloques", 289, 144, 145, 145),
    ("siete_bloques_pr3", 1094, 432, 662, 662),
]:
    checks[name] = {
        "star_plus_outside_equals_total": star + outside == total,
        "feasible_equals_outside": feasible == outside,
        "outside_fraction": round(outside / total, 4),
    }

# Movimiento mayor cfg3 chunk0: distribucion por tarea y por vecino
dist = {0: 3, 1: 14, 2: 5, 3: 1, 4: 5, 5: 2}
checks["bigmove_chunk0"] = {
    "tasks": sum(dist.values()),
    "alternatives_from_distribution": sum(k * v for k, v in dist.items()),
    "alternatives_from_neighbours": 21 + 26 + 10,
    "consistent_with_57": sum(k * v for k, v in dist.items()) == 57 == 21 + 26 + 10,
}

# Coste siete bloques: timeout 900 s, cinco+seis ~120 s => siete > ~780 s en serie
checks["siete_bloques_coste"] = {
    "casos_fuera_estrella": 662,
    "cota_inferior_segundos_serie": 780,
    "cota_inferior_s_por_caso": round(780 / 662, 3),
    "cota_inferior_4_procesos_s_si_uniforme": round(780 / 4, 1),
    "nota": "cota inferior, no estimacion: la cola por caso es desconocida; muestrear 10 casos antes de barrer",
}

# PR #5 leido en GitHub: 52 archivos, todos added; check exact-two-star success
checks["pr5"] = {"archivos": 52, "todos_added": True, "check": "exact-two-star success 2026-12-21T22:38:24Z"}

print(json.dumps(checks, indent=2, ensure_ascii=False))
assert all(v["star_plus_outside_equals_total"] and v["feasible_equals_outside"]
           for k, v in checks.items() if k.endswith("bloques") or k.endswith("pr3"))
assert checks["bigmove_chunk0"]["consistent_with_57"]
print("OK: cifras internamente consistentes")
