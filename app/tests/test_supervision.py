"""Tests de HU5 sobre el gestor de supervisión unificado."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from catalogo import Catalogo  # noqa: E402
from modelos import Investigador, Recurso, Tecnico  # noqa: E402
from supervision import GestorSupervision, SupervisionError  # noqa: E402


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestHU5(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.catalogo.anadir_recurso(Recurso("EQ01", "Microscopio"))
        self.catalogo.anadir_recurso(Recurso("EQ02", "Espectrómetro"))
        self.gestor = GestorSupervision()
        self.pepe = Tecnico("Pepe", "pepe@uco.es")
        self.rosa = Tecnico("Rosa", "rosa@uco.es")
        self.gestor.anadir_tecnico(self.pepe)
        self.gestor.anadir_tecnico(self.rosa)
        self.ana = Investigador("Ana", "ana@uco.es", validado=True)
        self.luis = Investigador("Luis", "luis@gmail.com", validado=True)

    def test_investigador_externo_tambien_puede_pedir_supervisor(self):
        reserva = self.catalogo.reservar(self.luis, "EQ01", h(10), h(12))
        self.gestor.solicitar(self.luis, reserva, self.pepe)
        self.assertIs(reserva.supervisor, self.pepe)

    def test_muestra_supervisores_disponibles_en_el_periodo(self):
        reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        self.gestor.solicitar(self.ana, reserva, self.pepe)
        self.assertEqual(self.gestor.disponibles(h(11), h(13)), [self.rosa])
        self.assertEqual(self.gestor.disponibles(h(12), h(14)), [self.pepe, self.rosa])

    def test_no_se_puede_elegir_un_supervisor_ocupado(self):
        r1 = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        r2 = self.catalogo.reservar(self.luis, "EQ02", h(11), h(13))
        self.gestor.solicitar(self.ana, r1, self.pepe)
        with self.assertRaises(SupervisionError):
            self.gestor.solicitar(self.luis, r2, self.pepe)

    def test_informa_si_no_hay_supervisores(self):
        self.catalogo.anadir_recurso(Recurso("EQ03", "Centrífuga"))
        r1 = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        r2 = self.catalogo.reservar(self.luis, "EQ02", h(10), h(12))
        r3 = self.catalogo.reservar(self.ana, "EQ03", h(11), h(13))
        self.gestor.solicitar(self.ana, r1, self.pepe)
        self.gestor.solicitar(self.luis, r2, self.rosa)
        self.assertEqual(self.gestor.disponibles(h(11), h(13)), [])
        with self.assertRaises(SupervisionError):
            self.gestor.solicitar(self.ana, r3, self.pepe)

    def test_ultimo_supervisor_para_el_investigador_uco(self):
        self.rosa.disponible = False  # solo queda Pepe
        externa = self.catalogo.reservar(self.luis, "EQ01", h(10), h(12))
        uco = self.catalogo.reservar(self.ana, "EQ02", h(10), h(12))
        sin_supervisor = self.gestor.asignar_por_prioridad([externa, uco])
        self.assertIs(uco.supervisor, self.pepe)
        self.assertEqual(sin_supervisor, [externa])

    def test_solo_para_reservas_propias(self):
        reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        with self.assertRaises(SupervisionError):
            self.gestor.solicitar(self.luis, reserva, self.pepe)


if __name__ == "__main__":
    unittest.main()