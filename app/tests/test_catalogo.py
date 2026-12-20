"""Tests de HU3, HU6 y HU7 sobre el catálogo unificado."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from catalogo import Catalogo  # noqa: E402
from modelos import (  # noqa: E402
    EstadoRecurso, Investigador, Recurso, ReservaError, TipoNotificacion,
)


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class BaseCatalogo(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.catalogo.anadir_recurso(Recurso("EQ01", "Microscopio"))
        self.catalogo.anadir_recurso(Recurso("EQ02", "Espectrómetro"))
        self.catalogo.anadir_recurso(Recurso("EQ03", "Centrifugadora", averiado=True))
        self.ana = Investigador("Ana", "ana@uco.es", validado=True)
        self.luis = Investigador("Luis", "luis@gmail.com", validado=True)


class TestHU3(BaseCatalogo):
    def test_muestra_recursos_disponibles(self):
        disponibles = [r.codigo for r in self.catalogo.recursos_disponibles(h(10))]
        self.assertEqual(disponibles, ["EQ01", "EQ02"])

    def test_muestra_nombre_y_estado(self):
        self.catalogo.reservar(self.ana, "EQ01", h(9), h(11))
        estados = {c: (n, e) for c, n, e in self.catalogo.listar_con_estado(h(10))}
        self.assertEqual(estados["EQ01"], ("Microscopio", EstadoRecurso.RESERVADO))
        self.assertEqual(estados["EQ02"], ("Espectrómetro", EstadoRecurso.LIBRE))
        self.assertEqual(estados["EQ03"], ("Centrifugadora", EstadoRecurso.FUERA_DE_SERVICIO))

    def test_estado_se_actualiza_al_reservar(self):
        recurso = self.catalogo.obtener_recurso("EQ02")
        self.catalogo.reservar(self.ana, "EQ02", h(10), h(12))
        self.assertEqual(recurso.estado(h(10)), EstadoRecurso.RESERVADO)
        self.assertNotIn(recurso, self.catalogo.recursos_disponibles(h(10)))
        self.assertEqual(recurso.estado(h(12)), EstadoRecurso.LIBRE)

    def test_no_reservar_en_tramo_ocupado(self):
        self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        with self.assertRaises(ReservaError):
            self.catalogo.reservar(self.luis, "EQ01", h(11), h(13))

    def test_si_reservar_tramo_contiguo(self):
        self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))
        self.catalogo.reservar(self.luis, "EQ01", h(12), h(13))

    def test_no_reservar_fuera_de_servicio(self):
        with self.assertRaises(ReservaError):
            self.catalogo.reservar(self.ana, "EQ03", h(10), h(11))

    def test_usuario_no_validado_no_reserva(self):
        pepe = Investigador("Pepe", "pepe@uco.es")
        with self.assertRaises(ReservaError):
            self.catalogo.reservar(pepe, "EQ01", h(10), h(11))


class TestHU6(BaseCatalogo):
    def setUp(self):
        super().setUp()
        self.reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))

    def test_cancelar_libera_el_recurso(self):
        self.catalogo.cancelar(self.ana, self.reserva, ahora=h(8))
        self.assertTrue(self.catalogo.obtener_recurso("EQ01").esta_libre(h(10), h(12)))

    def test_consultar_reservas_activas(self):
        self.assertEqual(self.catalogo.reservas_de(self.ana, ahora=h(8)), [self.reserva])

    def test_no_cancelar_reserva_ajena(self):
        with self.assertRaises(ReservaError):
            self.catalogo.cancelar(self.luis, self.reserva, ahora=h(8))

    def test_no_cancelar_reserva_finalizada(self):
        with self.assertRaises(ReservaError):
            self.catalogo.cancelar(self.ana, self.reserva, ahora=h(12))


class TestHU7(BaseCatalogo):
    def setUp(self):
        super().setUp()
        self.reserva = self.catalogo.reservar(self.ana, "EQ01", h(10), h(12))

    def test_notifica_al_confirmar(self):
        avisos = self.catalogo.notificaciones_de(self.ana)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].tipo, TipoNotificacion.CONFIRMADA)

    def test_notificacion_identifica_la_reserva(self):
        aviso = self.catalogo.notificaciones_de(self.ana)[0]
        self.assertEqual(aviso.recurso, "Microscopio")
        self.assertIn("01/12/2026 de 10:00 a 12:00", aviso.texto())

    def test_notifica_al_cancelar(self):
        self.catalogo.cancelar(self.ana, self.reserva, ahora=h(8))
        self.assertEqual(self.catalogo.notificaciones_de(self.ana)[0].tipo, TipoNotificacion.CANCELADA)

    def test_notifica_al_modificar(self):
        self.catalogo.modificar(self.ana, self.reserva, h(14), h(16), ahora=h(8))
        aviso = self.catalogo.notificaciones_de(self.ana)[0]
        self.assertEqual(aviso.tipo, TipoNotificacion.MODIFICADA)
        self.assertIn("de 14:00 a 16:00", aviso.texto())

    def test_modificar_a_tramo_ocupado_no_notifica(self):
        self.catalogo.reservar(self.luis, "EQ01", h(14), h(16))
        with self.assertRaises(ReservaError):
            self.catalogo.modificar(self.ana, self.reserva, h(15), h(17), ahora=h(8))
        self.assertEqual(len(self.catalogo.notificaciones_de(self.ana)), 1)
        self.assertEqual((self.reserva.inicio, self.reserva.fin), (h(10), h(12)))


if __name__ == "__main__":
    unittest.main()