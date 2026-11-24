"""
HU5. Solicitud de supervisión de un técnico

COMO investigador
QUIERO solicitar un técnico
PARA realizar pruebas y experimentos que precisen supervisión.

Validación:
1. Los investigadores, pertenezcan a la UCO o no, pueden solicitar supervisor.
2. Al solicitarlo se muestran los supervisores disponibles.
3. El investigador elige un supervisor disponible.
4. Si solo queda un supervisor disponible y existe una solicitud de un investigador UCO,
   tiene prioridad frente a investigadores externos.
"""

from dataclasses import dataclass


class SupervisionError(Exception):
    """Error relacionado con la supervisión."""


@dataclass
class Investigador:
    nombre: str
    es_uco: bool


@dataclass
class Supervisor:
    nombre: str
    disponible: bool = True


@dataclass
class SolicitudSupervision:
    investigador: Investigador
    supervisor: Supervisor


class SistemaSupervision:

    def __init__(self):
        self.supervisores = []
        self.solicitudes = []

    def agregar_supervisor(self, supervisor: Supervisor):
        self.supervisores.append(supervisor)

    def supervisores_disponibles(self):
        return [
            supervisor
            for supervisor in self.supervisores
            if supervisor.disponible
        ]

    def solicitar_supervision(
        self,
        investigador: Investigador,
        nombre_supervisor: str
    ):
        supervisor = next(
            (
                s for s in self.supervisores
                if s.nombre == nombre_supervisor
                and s.disponible
            ),
            None
        )

        if supervisor is None:
            raise SupervisionError(
                "El supervisor no está disponible."
            )

        supervisor.disponible = False

        solicitud = SolicitudSupervision(
            investigador,
            supervisor
        )

        self.solicitudes.append(solicitud)

        return (
            f"Supervisor {supervisor.nombre} "
            f"asignado correctamente."
        )

    def asignar_ultimo_supervisor(
        self,
        investigador_uco: Investigador,
        investigador_externo: Investigador
    ):
        disponibles = self.supervisores_disponibles()

        if len(disponibles) != 1:
            raise SupervisionError(
                "Esta operación requiere un único supervisor disponible."
            )

        supervisor = disponibles[0]

        if investigador_uco.es_uco:
            supervisor.disponible = False

            solicitud = SolicitudSupervision(
                investigador_uco,
                supervisor
            )

            self.solicitudes.append(solicitud)

            return solicitud

        raise SupervisionError(
            "El investigador UCO debe tener prioridad."
        )