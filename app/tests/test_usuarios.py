"""Tests de HU1 y HU8 sobre el gestor de usuarios unificado."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from modelos import (  # noqa: E402
    Administrador, EstadoSolicitud, Investigador, RegistroError,
)
from usuarios import GestorUsuarios  # noqa: E402


class BaseUsuarios(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorUsuarios()
        self.ana = Investigador("Ana López", "ana@uco.es")
        self.luis = Investigador("Luis Gómez", "luis@gmail.com")
        self.admin = Administrador("Carmen", "admin@uco.es")


class TestHU1(BaseUsuarios):
    def test_usuario_ya_registrado(self):
        self.gestor.registrar(self.ana)
        self.assertIn("ya está registrado", self.gestor.registrar(self.ana))

    def test_se_envia_solicitud_si_no_esta_registrado(self):
        self.assertIn("Solicitud de registro enviada", self.gestor.registrar(self.ana))

    def test_solicitud_queda_pendiente(self):
        self.gestor.registrar(self.ana)
        self.assertEqual(self.gestor.obtener_solicitud("ana@uco.es").estado,
                         EstadoSolicitud.PENDIENTE)

    def test_investigador_uco_tiene_prioridad(self):
        self.gestor.registrar(self.ana)
        self.assertEqual(self.gestor.obtener_solicitud("ana@uco.es").prioridad, 1)

    def test_investigador_externo_no_tiene_prioridad(self):
        self.gestor.registrar(self.luis)
        self.assertEqual(self.gestor.obtener_solicitud("luis@gmail.com").prioridad, 0)

    def test_error_si_no_existe_solicitud(self):
        with self.assertRaises(RegistroError):
            self.gestor.obtener_solicitud("nadie@uco.es")


class TestHU8(BaseUsuarios):
    def setUp(self):
        super().setUp()
        self.gestor.registrar(self.luis)  # el externo se registra primero
        self.gestor.registrar(self.ana)

    def test_ver_solicitudes_pendientes_uco_primero(self):
        pendientes = self.gestor.solicitudes_pendientes()
        self.assertEqual([s.investigador for s in pendientes], [self.ana, self.luis])

    def test_aprobar_valida_al_investigador(self):
        solicitud = self.gestor.obtener_solicitud("ana@uco.es")
        self.gestor.aprobar(self.admin, solicitud)
        self.assertEqual(solicitud.estado, EstadoSolicitud.APROBADA)
        self.assertTrue(self.ana.puede_reservar())

    def test_rechazar_impide_reservar(self):
        solicitud = self.gestor.obtener_solicitud("luis@gmail.com")
        self.gestor.rechazar(self.admin, solicitud)
        self.assertEqual(solicitud.estado, EstadoSolicitud.RECHAZADA)
        self.assertFalse(self.luis.puede_reservar())

    def test_revisadas_no_aparecen_como_pendientes(self):
        self.gestor.aprobar(self.admin, self.gestor.obtener_solicitud("ana@uco.es"))
        self.assertEqual([s.investigador for s in self.gestor.solicitudes_pendientes()], [self.luis])

    def test_solo_un_administrador_puede_revisar(self):
        with self.assertRaises(RegistroError):
            self.gestor.aprobar(self.luis, self.gestor.obtener_solicitud("ana@uco.es"))

    def test_no_se_revisa_dos_veces(self):
        solicitud = self.gestor.obtener_solicitud("ana@uco.es")
        self.gestor.aprobar(self.admin, solicitud)
        with self.assertRaises(RegistroError):
            self.gestor.rechazar(self.admin, solicitud)


if __name__ == "__main__":
    unittest.main()