import os
import sys
import unittest

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "src"
    )
)

from supervision_tecnico import (
    SistemaSupervision,
    Investigador,
    Supervisor,
    SupervisionError
)


class TestHU5(unittest.TestCase):

    def setUp(self):

        self.sistema = SistemaSupervision()

        self.supervisor_1 = Supervisor(
            "Pedro Ruiz"
        )

        self.supervisor_2 = Supervisor(
            "Laura Gómez"
        )

        self.sistema.agregar_supervisor(
            self.supervisor_1
        )

        self.sistema.agregar_supervisor(
            self.supervisor_2
        )

        self.uco = Investigador(
            "Ana López",
            True
        )

        self.externo = Investigador(
            "John Smith",
            False
        )

    # Criterio 1
    def test_cualquier_investigador_puede_solicitar_supervisor(self):

        mensaje = self.sistema.solicitar_supervision(
            self.externo,
            "Pedro Ruiz"
        )

        self.assertIn(
            "asignado correctamente",
            mensaje
        )

    # Criterio 2
    def test_muestra_supervisores_disponibles(self):

        disponibles = (
            self.sistema.supervisores_disponibles()
        )

        self.assertEqual(
            len(disponibles),
            2
        )

    # Criterio 3
    def test_elegir_supervisor_disponible(self):

        mensaje = self.sistema.solicitar_supervision(
            self.uco,
            "Pedro Ruiz"
        )

        self.assertIn(
            "Pedro Ruiz",
            mensaje
        )

    # Criterio 4
    def test_prioridad_investigador_uco(self):

        sistema = SistemaSupervision()

        sistema.agregar_supervisor(
            Supervisor("Único Supervisor")
        )

        solicitud = sistema.asignar_ultimo_supervisor(
            self.uco,
            self.externo
        )

        self.assertEqual(
            solicitud.investigador.nombre,
            "Ana López"
        )

    def test_error_supervisor_no_disponible(self):

        self.sistema.solicitar_supervision(
            self.uco,
            "Pedro Ruiz"
        )

        with self.assertRaises(
            SupervisionError
        ):
            self.sistema.solicitar_supervision(
                self.externo,
                "Pedro Ruiz"
            )


if __name__ == "__main__":
    unittest.main()