"""Tests del modelo de clases común."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from modelos import (  # noqa: E402
    EstadoRecurso, EstadoSolicitud, Investigador, Recurso, Reserva,
    SolicitudRegistro, Tecnico, TipoRecurso, Usuario,
)


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestUsuarios(unittest.TestCase):
    def test_investigador_uco_por_correo(self):
        ana = Investigador("Ana", "ana@uco.es")
        self.assertTrue(ana.es_uco())
        self.assertEqual(ana.prioridad, 1)

    def test_investigador_externo_sin_prioridad(self):
        luis = Investigador("Luis", "luis@gmail.com")
        self.assertFalse(luis.es_uco())
        self.assertEqual(luis.prioridad, 0)

    def test_correo_uco_en_mayusculas(self):
        self.assertTrue(Investigador("Eva", "EVA@UCO.ES").es_uco())

    def test_solo_usuarios_validados_pueden_reservar(self):
        self.assertFalse(Investigador("Ana", "ana@uco.es").puede_reservar())
        self.assertTrue(Investigador("Ana", "ana@uco.es", validado=True).puede_reservar())

    def test_tecnico_es_un_usuario(self):
        self.assertIsInstance(Tecnico("Pepe", "pepe@uco.es"), Usuario)

    def test_solicitud_hereda_la_prioridad_del_investigador(self):
        solicitud = SolicitudRegistro(Investigador("Ana", "ana@uco.es"))
        self.assertEqual(solicitud.estado, EstadoSolicitud.PENDIENTE)
        self.assertEqual(solicitud.prioridad, 1)


class TestRecursos(unittest.TestCase):
    def setUp(self):
        self.microscopio = Recurso("EQ01", "Microscopio")
        self.ana = Investigador("Ana", "ana@uco.es", validado=True)

    def test_recurso_por_defecto_es_un_equipo(self):
        self.assertEqual(self.microscopio.tipo, TipoRecurso.EQUIPO)

    def test_estado_libre_reservado_y_fuera_de_servicio(self):
        self.microscopio.reservas.append(Reserva(self.ana, self.microscopio, h(10), h(12)))
        self.assertEqual(self.microscopio.estado(h(9)), EstadoRecurso.LIBRE)
        self.assertEqual(self.microscopio.estado(h(10)), EstadoRecurso.RESERVADO)
        self.assertEqual(self.microscopio.estado(h(12)), EstadoRecurso.LIBRE)  # límite: a las 12 ya acabó
        self.microscopio.averiado = True
        self.assertEqual(self.microscopio.estado(h(9)), EstadoRecurso.FUERA_DE_SERVICIO)

    def test_esta_libre_detecta_solapes(self):
        self.microscopio.reservas.append(Reserva(self.ana, self.microscopio, h(10), h(12)))
        self.assertFalse(self.microscopio.esta_libre(h(11), h(13)))
        self.assertTrue(self.microscopio.esta_libre(h(12), h(14)))  # tramo contiguo: sí se puede

    def test_informacion_del_recurso(self):
        lab = Recurso("LAB01", "Laboratorio de química", TipoRecurso.LABORATORIO,
                      "Laboratorio con campana", "Edificio C3", "Dra. Ruiz")
        info = lab.informacion()
        self.assertEqual(info["tipo"], "Laboratorio")
        self.assertEqual(info["ubicacion"], "Edificio C3")
        self.assertEqual(info["disponible"], "Sí")


if __name__ == "__main__":
    unittest.main()