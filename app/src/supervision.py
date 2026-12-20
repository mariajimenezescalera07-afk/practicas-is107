"""
Solicitud de supervisión de un técnico durante una reserva.

Historia de usuario que cubre:
  HU5. Solicitud de supervisión de un técnico
"""

from __future__ import annotations

from datetime import datetime

from modelos import Investigador, Reserva, Tecnico


class SupervisionError(Exception):
    """Error al solicitar o asignar un supervisor."""


class GestorSupervision:
    """Asigna técnicos supervisores a las reservas que lo necesitan."""

    def __init__(self):
        self._tecnicos: list[Tecnico] = []
        self._supervisadas: list[Reserva] = []

    def anadir_tecnico(self, tecnico: Tecnico) -> None:
        self._tecnicos.append(tecnico)

    def disponibles(self, inicio: datetime, fin: datetime) -> list[Tecnico]:
        # Criterio 2: técnicos libres durante el periodo reservado
        return [t for t in self._tecnicos if t.disponible and self._esta_libre(t, inicio, fin)]

    def solicitar(self, investigador: Investigador, reserva: Reserva, tecnico: Tecnico) -> None:
        # Criterios 1 y 3: cualquier investigador (UCO o externo) elige un supervisor disponible
        if reserva.usuario is not investigador:
            raise SupervisionError("Solo puedes pedir supervisión para tus propias reservas")
        libres = self.disponibles(reserva.inicio, reserva.fin)
        if not libres:
            # Criterio 5: se informa si no hay supervisores en ese periodo
            raise SupervisionError("No hay supervisores disponibles para ese periodo")
        if tecnico not in libres:
            raise SupervisionError(f"{tecnico.nombre} no está disponible en ese periodo")
        self._asignar(reserva, tecnico)

    def asignar_por_prioridad(self, peticiones: list[Reserva]) -> list[Reserva]:
        """Criterio 4: si no hay técnicos para todos, los investigadores UCO van primero.

        Devuelve las reservas que se han quedado sin supervisor.
        """
        sin_supervisor = []
        ordenadas = sorted(peticiones, key=lambda r: r.usuario.prioridad, reverse=True)
        for reserva in ordenadas:
            libres = self.disponibles(reserva.inicio, reserva.fin)
            if libres:
                self._asignar(reserva, libres[0])
            else:
                sin_supervisor.append(reserva)
        return sin_supervisor

    def _asignar(self, reserva: Reserva, tecnico: Tecnico) -> None:
        reserva.supervisor = tecnico
        self._supervisadas.append(reserva)

    def _esta_libre(self, tecnico: Tecnico, inicio: datetime, fin: datetime) -> bool:
        return not any(r.supervisor is tecnico and r.solapa_con(inicio, fin)
                       for r in self._supervisadas)