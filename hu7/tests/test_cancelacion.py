"""Tests de los criterios de validación de la HU6."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from equipos import Catalogo, Equipo, ReservaError, Usuario  # noqa: E402


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestHU6(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.catalogo.anadir_equipo(Equipo("EQ01", "Microscopio"))
        self.ana = Usuario("Ana", registrado=True, validado=True)
        self.luis = Usuario("Luis", registrado=True, validado=True)
        self.reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))

    # Nominal: cancelar una reserva propia futura libera el equipo
    def test_cancelar_libera_el_equipo(self):
        self.catalogo.cancelar(self.ana, self.reserva, ahora=h(8))
        equipo = self.catalogo.obtener_equipo("EQ01")
        self.assertTrue(equipo.esta_libre(h(10), h(12)))

        # Nominal: el investigador consulta sus reservas activas
    def test_consultar_reservas_activas(self):
        activas = self.catalogo.reservas_de(self.ana, ahora=h(8))
        self.assertEqual(activas, [self.reserva])

    # Excepción: no se puede cancelar la reserva de otro usuario
    def test_no_cancelar_reserva_ajena(self):
        with self.assertRaises(ReservaError):
            self.catalogo.cancelar(self.luis, self.reserva, ahora=h(8))

    # Límite: no se puede cancelar justo cuando la reserva ha finalizado
    def test_no_cancelar_reserva_finalizada(self):
        with self.assertRaises(ReservaError):
            self.catalogo.cancelar(self.ana, self.reserva, ahora=h(12))