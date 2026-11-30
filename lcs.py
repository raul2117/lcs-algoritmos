"""
Subsecuencia común más larga (LCS) - tres aproximaciones.

  A) lcs_recursiva   -> recursión directa, sin memorización.  O(2^(n+m)) tiempo.
  B) lcs_hirschberg  -> divide y vencerás de Hirschberg.       O(n*m) tiempo, O(min(n,m)) espacio.
  C) lcs_pd          -> programación dinámica tabular.         O(n*m) tiempo y espacio.

Las tres funciones devuelven la propia subsecuencia (una cadena), no solo su
longitud, para poder comprobar que el resultado es correcto.
"""

import sys

# La versión recursiva y la de Hirschberg usan recursión; la primera puede
# llegar a una profundidad n+m, así que subimos el límite por seguridad.
sys.setrecursionlimit(10_000)


# ---------------------------------------------------------------------------
# Versión A: recursiva directa
# ---------------------------------------------------------------------------
def lcs_recursiva(x: str, y: str) -> str:
    """Aplica directamente la recurrencia de la LCS sin guardar resultados.

    LCS(i, j) = ""                                   si i == 0 o j == 0
              = LCS(i-1, j-1) + x[i-1]               si x[i-1] == y[j-1]
              = la más larga de LCS(i-1, j), LCS(i, j-1) en otro caso
    """

    def rec(i: int, j: int) -> str:
        if i == 0 or j == 0:
            return ""
        if x[i - 1] == y[j - 1]:
            return rec(i - 1, j - 1) + x[i - 1]
        a = rec(i - 1, j)
        b = rec(i, j - 1)
        return a if len(a) >= len(b) else b

    return rec(len(x), len(y))


# ---------------------------------------------------------------------------
# Función auxiliar compartida: última fila de la tabla de longitudes
# ---------------------------------------------------------------------------
def _ultima_fila(x: str, y: str) -> list:
    """Devuelve la última fila de la tabla de longitudes de LCS(x, y)
    guardando solo dos filas, es decir, en espacio O(len(y))."""
    anterior = [0] * (len(y) + 1)
    for cx in x:
        actual = [0] * (len(y) + 1)
        for j, cy in enumerate(y, start=1):
            if cx == cy:
                actual[j] = anterior[j - 1] + 1
            else:
                actual[j] = actual[j - 1] if actual[j - 1] > anterior[j] else anterior[j]
        anterior = actual
    return anterior


# ---------------------------------------------------------------------------
# Versión B: divide y vencerás (Hirschberg, 1975)
# ---------------------------------------------------------------------------
def lcs_hirschberg(x: str, y: str) -> str:
    """Parte x por la mitad, calcula hacia delante la LCS de la mitad
    izquierda con cada prefijo de y y hacia atrás la de la mitad derecha con
    cada sufijo de y. El punto k que maximiza la suma indica dónde partir y.
    Se resuelven recursivamente los dos subproblemas y se concatenan."""
    n, m = len(x), len(y)

    # Casos base
    if n == 0 or m == 0:
        return ""
    if n == 1:
        return x if x in y else ""

    mitad = n // 2
    izq = _ultima_fila(x[:mitad], y)                 # L1[k] = LCS(x[:mitad], y[:k])
    der = _ultima_fila(x[mitad:][::-1], y[::-1])     # L2[k] = LCS(x[mitad:], y[m-k:])

    # Elegimos el corte k de y que maximiza L1[k] + L2[m-k]
    mejor_k, mejor = 0, -1
    for k in range(m + 1):
        valor = izq[k] + der[m - k]
        if valor > mejor:
            mejor, mejor_k = valor, k

    return (lcs_hirschberg(x[:mitad], y[:mejor_k]) +
            lcs_hirschberg(x[mitad:], y[mejor_k:]))


# ---------------------------------------------------------------------------
# Versión C: programación dinámica tabular
# ---------------------------------------------------------------------------
def lcs_pd(x: str, y: str) -> str:
    """Rellena la tabla completa (n+1) x (m+1) de abajo arriba y después
    reconstruye la subsecuencia recorriendo la tabla desde (n, m)."""
    n, m = len(x), len(y)
    tabla = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        fila, fila_ant, cx = tabla[i], tabla[i - 1], x[i - 1]
        for j in range(1, m + 1):
            if cx == y[j - 1]:
                fila[j] = fila_ant[j - 1] + 1
            else:
                fila[j] = fila[j - 1] if fila[j - 1] > fila_ant[j] else fila_ant[j]

    # Reconstrucción (traceback)
    resultado = []
    i, j = n, m
    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:
            resultado.append(x[i - 1])
            i -= 1
            j -= 1
        elif tabla[i - 1][j] >= tabla[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(resultado))


VERSIONES = {
    "A_recursiva": lcs_recursiva,
    "B_hirschberg": lcs_hirschberg,
    "C_pd": lcs_pd,
}


def es_subsecuencia(s: str, t: str) -> bool:
    """True si s es subsecuencia de t."""
    it = iter(t)
    return all(c in it for c in s)


if __name__ == "__main__":
    a, b = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("ABCBDAB", "BDCABA")
    for nombre, f in VERSIONES.items():
        r = f(a, b)
        print(f"{nombre:13s} -> '{r}' (longitud {len(r)})")
