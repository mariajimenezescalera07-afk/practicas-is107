"""Tests de HU2 (consulta del catálogo) sobre el catálogo unificado."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from catalogo import Catalogo  # noqa: E402
from modelos import Investigador, Recurso, TipoRecurso  # noqa: E402


def h(hora: int) -> datetime:
    return datetime(2026, 12, 1, hora)


class TestHU2(unittest.TestCase):
    def setUp(self):
        self.catalogo = Catalogo()
        self.catalogo.anadir_recurso(Recurso(
            "EQ01", "Microscopio", TipoRecurso.EQUIPO,
            "Observación de muestras", "Laboratorio A", "Ana"))
        self.catalogo.anadir_recurso(Recurso(
            "EQ02", "Centrífuga", TipoRecurso.EQUIPO,
            "Separación de muestras", "Laboratorio B", "Luis", averiado=True))
        self.catalogo.anadir_recurso(Recurso(
            "LAB01", "Laboratorio de análisis", TipoRecurso.LABORATORIO,
            "Análisis de muestras", "Edificio C", "Marta"))

    def test_se_puede_consultar_el_catalogo(self):
        self.assertEqual(len(self.catalogo.listar_recursos()), 3)

    def test_muestra_equipos_y_laboratorios(self):
        recursos = self.catalogo.listar_recursos()
        self.assertEqual(sum(r.tipo == TipoRecurso.EQUIPO for r in recursos), 2)
        self.assertEqual(sum(r.tipo == TipoRecurso.LABORATORIO for r in recursos), 1)

    def test_tambien_muestra_recursos_no_disponibles(self):
        self.assertIn("EQ02", [r.codigo for r in self.catalogo.listar_recursos()])

    def test_recurso_inexistente(self):
        with self.assertRaises(KeyError):
            self.catalogo.obtener_recurso("EQ99")

    def test_detalle_contiene_toda_la_informacion(self):
        detalle = self.catalogo.obtener_recurso("EQ02").informacion()
        self.assertEqual(detalle["nombre"], "Centrífuga")
        self.assertEqual(detalle["descripcion"], "Separación de muestras")
        self.assertEqual(detalle["ubicacion"], "Laboratorio B")
        self.assertEqual(detalle["responsable"], "Luis")
        self.assertEqual(detalle["disponible"], "No")

    def test_catalogo_ordenado_por_tipo_y_nombre(self):
        codigos = [r.codigo for r in self.catalogo.listar_recursos()]
        self.assertEqual(codigos, ["EQ02", "EQ01", "LAB01"])

    def test_listado_claro_con_disponibilidad(self):
        ana = Investigador("Ana", "ana@uco.es", validado=True)
        self.catalogo.reservar(ana, "LAB01", h(10), h(12))
        listado = self.catalogo.listar_con_disponibilidad(h(11))
        self.assertEqual(listado, [
            ("EQ02", "Equipo", "Centrífuga", "Fuera de servicio"),
            ("EQ01", "Equipo", "Microscopio", "Libre"),
            ("LAB01", "Laboratorio", "Laboratorio de análisis", "Reservado"),
        ])


if __name__ == "__main__":
    unittest.main()