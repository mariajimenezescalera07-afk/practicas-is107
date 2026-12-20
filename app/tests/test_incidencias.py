"""Tests de HU4 sobre el gestor de incidencias unificado."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from catalogo import Catalogo  # noqa: E402
from incidencias import GestorIncidencias, IncidenciaError  # noqa: E402
from modelos import (  # noqa: E402
    Administrador, EstadoRecurso, Investigador, Recurso, ReservaError, Tecnico,
)


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestHU4(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.microscopio = Recurso("EQ01", "Microscopio")
        self.catalogo.anadir_recurso(self.microscopio)
        self.gestor = GestorIncidencias()
        self.ana = Investigador("Ana", "ana@uco.es", validado=True)
        self.pepe = Tecnico("Pepe", "pepe@uco.es", validado=True)

    def test_investigador_puede_poner_incidencia(self):
        self.gestor.registrar(self.ana, self.microscopio, "No enciende")
        self.assertTrue(self.microscopio.averiado)

    def test_tecnico_puede_poner_incidencia(self):
        self.gestor.registrar(self.pepe, self.microscopio, "Lente rota")
        self.assertTrue(self.microscopio.averiado)

    def test_incidencia_sin_descripcion_no_se_admite(self):
        with self.assertRaises(IncidenciaError):
            self.gestor.registrar(self.ana, self.microscopio, "   ")

    def test_administrador_no_pone_incidencias(self):
        with self.assertRaises(IncidenciaError):
            self.gestor.registrar(Administrador("Carmen", "admin@uco.es"), self.microscopio, "Roto")

    def test_tecnico_ve_los_averiados(self):
        self.gestor.registrar(self.ana, self.microscopio, "No enciende")
        self.assertEqual(self.gestor.averiados(self.pepe), [self.microscopio])

    def test_investigador_no_ve_los_averiados(self):
        with self.assertRaises(IncidenciaError):
            self.gestor.averiados(self.ana)

    def test_recurso_averiado_no_se_puede_reservar(self):
        self.gestor.registrar(self.ana, self.microscopio, "No enciende")
        with self.assertRaises(ReservaError):
            self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))

    def test_al_reparar_vuelve_a_estar_disponible(self):
        self.gestor.registrar(self.ana, self.microscopio, "No enciende")
        self.gestor.reparar(self.pepe, self.microscopio)
        self.assertEqual(self.microscopio.estado(h(10)), EstadoRecurso.LIBRE)
        self.assertEqual(self.gestor.averiados(self.pepe), [])
        self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))  # ya se puede reservar


if __name__ == "__main__":
    unittest.main()