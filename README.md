# Subsecuencia común más larga (LCS): recursiva, Hirschberg y programación dinámica

Actividad 1 — Diseño, análisis y comparación de algoritmos.

## Contenido

| Fichero | Qué hace |
|---|---|
| `lcs.py` | Las tres versiones: `lcs_recursiva` (A), `lcs_hirschberg` (B) y `lcs_pd` (C) |
| `tests.py` | Juego de pruebas (casos límite, ejemplos clásicos y comparación cruzada aleatoria) |
| `experimentos.py` | Mide tiempo de CPU y memoria pico y genera tablas CSV y gráficas |
| `Makefile` | Ejecuta todo con un único comando |

## Requisitos

- Python 3.8 o superior (probado con Python 3.13).
- `matplotlib` solo para las gráficas (`pip install matplotlib`). Si no está instalado, los experimentos se ejecutan igual y solo se omiten las imágenes.
- No se usa ninguna librería de LCS.

## Ejecución

```bash
make                # tests + experimentos (unos 30 segundos)
make test           # solo los tests
make experimentos   # solo los experimentos
make demo           # ejemplo rápido con ABCBDAB / BDCABA
```

Sin `make` (por ejemplo en Windows):

```bash
python tests.py
python experimentos.py
```

Los resultados se guardan en `resultados/`:

- `resultados.csv`: tiempo y memoria de cada versión para cada tamaño.
- `peor_caso_recursiva.csv`: llamadas de la versión recursiva frente a la fórmula teórica.
- `tiempo_pequena.png`, `tiempo_grande.png`, `memoria_grande.png`: gráficas.

Las cadenas se generan con semilla fija (2026), así que los resultados son reproducibles.
