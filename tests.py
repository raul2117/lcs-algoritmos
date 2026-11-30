"""Juego de pruebas: casos límite conocidos y comparación cruzada aleatoria."""

import random
import unittest

from lcs import lcs_recursiva, lcs_hirschberg, lcs_pd, es_subsecuencia

TODAS = [lcs_recursiva, lcs_hirschberg, lcs_pd]
RAPIDAS = [lcs_hirschberg, lcs_pd]


class TestLCS(unittest.TestCase):

    def comprobar(self, funciones, x, y, longitud):
        for f in funciones:
            r = f(x, y)
            self.assertEqual(len(r), longitud, f"{f.__name__}({x!r}, {y!r})")
            self.assertTrue(es_subsecuencia(r, x) and es_subsecuencia(r, y),
                            f"{f.__name__} no devuelve una subsecuencia común")

    def test_casos_limite(self):
        self.comprobar(TODAS, "", "", 0)
        self.comprobar(TODAS, "ABC", "", 0)
        self.comprobar(TODAS, "", "ABC", 0)
        self.comprobar(TODAS, "A", "A", 1)
        self.comprobar(TODAS, "A", "B", 0)
        self.comprobar(TODAS, "ABC", "DEF", 0)
        self.comprobar(TODAS, "IGUAL", "IGUAL", 5)

    def test_ejemplos_clasicos(self):
        self.comprobar(TODAS, "ABCBDAB", "BDCABA", 4)    # Cormen et al.
        self.comprobar(TODAS, "AGGTAB", "GXTXAYB", 4)    # "GTAB"
        # Ejemplo de ADN de Cormen et al. (LCS de longitud 20); demasiado
        # largo para la versión recursiva, así que solo se prueban B y C.
        self.comprobar(RAPIDAS, "ACCGGTCGAGTGCGCGGAAGCCGGCCGAA",
                       "GTCGTTCGGAATGCCGTTGCTCTGTAAA", 20)

    def test_aleatorio_pequeno(self):
        """Las tres versiones deben coincidir en longitud en cadenas cortas."""
        rnd = random.Random(1)
        for _ in range(200):
            x = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 9)))
            y = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 9)))
            esperado = len(lcs_pd(x, y))
            self.comprobar(TODAS, x, y, esperado)

    def test_aleatorio_grande(self):
        """B y C deben coincidir en cadenas de cientos de símbolos."""
        rnd = random.Random(2)
        for _ in range(10):
            x = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(100, 400)))
            y = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(100, 400)))
            self.comprobar(RAPIDAS, x, y, len(lcs_pd(x, y)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
