"""Tests de los criterios de validación de la HU7."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from equipos import Catalogo, Equipo, ReservaError, TipoNotificacion, Usuario  # noqa: E402


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestHU7(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.catalogo.anadir_equipo(Equipo("EQ01", "Microscopio"))
        self.ana = Usuario("Ana", registrado=True, validado=True)
        self.luis = Usuario("Luis", registrado=True, validado=True)
        self.reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))

    # Nominal: al reservar se notifica la confirmación
    def test_notifica_al_confirmar(self):
        avisos = self.catalogo.notificaciones_de(self.ana)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].tipo, TipoNotificacion.CONFIRMADA)

    # Nominal: la notificación identifica la reserva (recurso, fecha y franja)
    def test_notificacion_identifica_la_reserva(self):
        aviso = self.catalogo.notificaciones_de(self.ana)[0]
        self.assertEqual(aviso.equipo, "Microscopio")
        self.assertIn("01/12/2026 de 10:00 a 12:00", aviso.texto())

    # Nominal: al cancelar se notifica la cancelación
    def test_notifica_al_cancelar(self):
        self.catalogo.cancelar(self.ana, self.reserva, ahora=h(8))
        self.assertEqual(self.catalogo.notificaciones_de(self.ana)[0].tipo, TipoNotificacion.CANCELADA)

    # Nominal: al modificar se notifica con el horario nuevo
    def test_notifica_al_modificar(self):
        self.catalogo.modificar(self.ana, self.reserva, h(14), h(16), ahora=h(8))
        self.assertEqual(self.catalogo.notificaciones_de(self.ana)[0].tipo, TipoNotificacion.MODIFICADA)
        self.assertIn("de 14:00 a 16:00", self.catalogo.notificaciones_de(self.ana)[0].texto())

    # Excepción: si la modificación falla, no se notifica nada
    def test_modificar_a_tramo_ocupado_no_notifica(self):
        self.catalogo.reservar(self.luis, "EQ01", h(14), h(16))
        with self.assertRaises(ReservaError):
            self.catalogo.modificar(self.ana, self.reserva, h(15), h(17), ahora=h(8))
        self.assertEqual(len(self.catalogo.notificaciones_de(self.ana)), 1)