"""
Experimentos: tiempo de CPU y memoria pico de las tres versiones de LCS.

  - Tiempo de CPU: time.process_time(), mediana de REPETICIONES medidas. Las
    llamadas muy rápidas se repiten en bucle hasta sumar TIEMPO_MINIMO.
  - Memoria pico: tracemalloc (memoria reservada por Python durante la
    llamada). Se mide en una ejecución aparte, porque tracemalloc ralentiza
    el programa y falsearía los tiempos.

Se hacen dos series:
  1) Serie pequeña (n = 6..16): las tres versiones. La recursiva no puede ir
     más allá porque su coste es exponencial.
  2) Serie grande (n = 250..2000): solo Hirschberg y PD.
  3) Peor caso de la recursiva (n = 4..12): se cuentan las llamadas y se
     comparan con la fórmula teórica 2*C(2n, n) - 1.

Los resultados se guardan en resultados/*.csv y resultados/*.png.
"""

import csv
import os
import random
import statistics
import time
import tracemalloc

from lcs import VERSIONES, es_subsecuencia

SEMILLA = 2026
ALFABETO = "ACGT"
REPETICIONES = 3
TIEMPO_MINIMO = 0.2   # segundos de CPU por medida, como mínimo
TAMANOS_PEQUENOS = [6, 8, 10, 12, 14, 16]
TAMANOS_GRANDES = [250, 500, 1000, 1500, 2000]
TAMANOS_PEOR_CASO = [4, 6, 8, 10, 12]
CARPETA = "resultados"


def generar_pareja(n: int, rnd: random.Random):
    """Dos cadenas aleatorias de longitud n sobre el alfabeto del ADN."""
    x = "".join(rnd.choice(ALFABETO) for _ in range(n))
    y = "".join(rnd.choice(ALFABETO) for _ in range(n))
    return x, y


def llamadas_recursiva(x: str, y: str) -> int:
    """Cuenta las llamadas que hace la versión A (misma recurrencia)."""
    def rec(i, j):
        if i == 0 or j == 0:
            return 1
        if x[i - 1] == y[j - 1]:
            return 1 + rec(i - 1, j - 1)
        return 1 + rec(i - 1, j) + rec(i, j - 1)
    return rec(len(x), len(y))


def serie_peor_caso():
    """Peor caso de la versión A: x e y no comparten ningún símbolo, así que
    nunca se toma la diagonal. El número de llamadas es 2*C(n+m, n) - 1."""
    from math import comb
    filas = []
    for n in TAMANOS_PEOR_CASO:
        x, y = "A" * n, "C" * n
        t, _ = medir_tiempo(VERSIONES["A_recursiva"], x, y)
        llamadas = llamadas_recursiva(x, y)
        teorico = 2 * comb(2 * n, n) - 1
        assert llamadas == teorico
        filas.append({"n": n, "llamadas": llamadas, "teorico": teorico, "tiempo_s": t})
        print(f"[peor caso] n={n:3d} llamadas={llamadas:10d} (teórico {teorico}) "
              f"t={t:.5f} s", flush=True)
    return filas


def medir_tiempo(f, x, y):
    """Tiempo de CPU por llamada (mediana de REPETICIONES medidas).

    El reloj de CPU tiene poca resolución en algunos sistemas (en Windows
    avanza en saltos de ~15,6 ms), así que si una llamada dura menos de
    TIEMPO_MINIMO se repite k veces dentro de la misma medida y se divide
    entre k. k se duplica hasta superar ese umbral."""
    k = 1
    while True:
        t0 = time.process_time()
        for _ in range(k):
            r = f(x, y)
        total = time.process_time() - t0
        if total >= TIEMPO_MINIMO:
            break
        k *= 2
    tiempos = [total / k]
    for _ in range(REPETICIONES - 1):
        t0 = time.process_time()
        for _ in range(k):
            f(x, y)
        tiempos.append((time.process_time() - t0) / k)
    return statistics.median(tiempos), r


def medir_memoria(f, x, y):
    tracemalloc.start()
    tracemalloc.reset_peak()
    f(x, y)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico


def ejecutar_serie(nombre_serie, tamanos, versiones, rnd):
    filas = []
    for n in tamanos:
        x, y = generar_pareja(n, rnd)
        longitudes = set()
        for nombre in versiones:
            f = VERSIONES[nombre]
            t, r = medir_tiempo(f, x, y)
            mem = medir_memoria(f, x, y)
            assert es_subsecuencia(r, x) and es_subsecuencia(r, y)
            longitudes.add(len(r))
            filas.append({"serie": nombre_serie, "n": n, "version": nombre,
                          "lcs": len(r), "tiempo_s": t, "memoria_kib": mem / 1024})
            print(f"[{nombre_serie}] n={n:5d} {nombre:13s} |LCS|={len(r):5d} "
                  f"t={t:10.5f} s  mem={mem / 1024:10.1f} KiB", flush=True)
        assert len(longitudes) == 1, "Las versiones no coinciden en la longitud"
    return filas


def guardar_csv(filas, ruta):
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)


def graficar(filas, metrica, etiqueta, titulo, ruta, log=False):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib no está instalado: se omiten las gráficas.")
        return
    nombres = {"A_recursiva": "A - Recursiva", "B_hirschberg": "B - Hirschberg",
               "C_pd": "C - Prog. dinámica"}
    estilos = {"A_recursiva": "o-", "B_hirschberg": "s-", "C_pd": "^-"}
    fig, ax = plt.subplots(figsize=(6, 3.6), dpi=150)
    for v in sorted({f["version"] for f in filas}):
        datos = [f for f in filas if f["version"] == v]
        ax.plot([d["n"] for d in datos], [d[metrica] for d in datos],
                estilos[v], label=nombres[v])
    if log:
        ax.set_yscale("log")
    ax.set_xlabel("Longitud de las cadenas (n = m)")
    ax.set_ylabel(etiqueta)
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(ruta)
    plt.close(fig)


def main():
    os.makedirs(CARPETA, exist_ok=True)
    rnd = random.Random(SEMILLA)

    pequenas = ejecutar_serie("pequena", TAMANOS_PEQUENOS, list(VERSIONES), rnd)
    grandes = ejecutar_serie("grande", TAMANOS_GRANDES, ["B_hirschberg", "C_pd"], rnd)

    peor = serie_peor_caso()

    guardar_csv(pequenas + grandes, os.path.join(CARPETA, "resultados.csv"))
    guardar_csv(peor, os.path.join(CARPETA, "peor_caso_recursiva.csv"))

    graficar(pequenas, "tiempo_s", "Tiempo de CPU (s, escala log)",
             "Serie pequeña: tiempo", os.path.join(CARPETA, "tiempo_pequena.png"), log=True)
    graficar(grandes, "tiempo_s", "Tiempo de CPU (s)",
             "Serie grande: tiempo", os.path.join(CARPETA, "tiempo_grande.png"))
    graficar(grandes, "memoria_kib", "Memoria pico (KiB, escala log)",
             "Serie grande: memoria", os.path.join(CARPETA, "memoria_grande.png"), log=True)
    print(f"\nResultados guardados en la carpeta '{CARPETA}/'.")


if __name__ == "__main__":
    main()
