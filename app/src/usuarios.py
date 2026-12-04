"""
Registro de investigadores y gestión de solicitudes.

Historias de usuario que cubre:
  HU1. Registro de investigadores de la UCO
  HU8. Revisión y aprobación de solicitudes de registro
"""

from __future__ import annotations

from modelos import (
    Administrador,
    EstadoSolicitud,
    Investigador,
    RegistroError,
    SolicitudRegistro,
)


class GestorUsuarios:
    """Da de alta investigadores y permite al administrador validarlos."""

    def __init__(self):
        self._usuarios: dict[str, Investigador] = {}
        self._solicitudes: list[SolicitudRegistro] = []

    # ------------------------------------------------------------------
    # HU1: registro de investigadores
    # ------------------------------------------------------------------

    def registrar(self, investigador: Investigador) -> str:
        # Criterios 1 y 2: si ya está registrado se avisa; si no, se crea la solicitud
        if self.existe_usuario(investigador.correo):
            return "El investigador ya está registrado. Redirigiendo al inicio de sesión."

        self._usuarios[investigador.correo] = investigador
        self._solicitudes.append(SolicitudRegistro(investigador))
        return "Solicitud de registro enviada correctamente. Pendiente de aprobación."

    def existe_usuario(self, correo: str) -> bool:
        return correo in self._usuarios

    def obtener_solicitud(self, correo: str) -> SolicitudRegistro:
        for solicitud in self._solicitudes:
            if solicitud.investigador.correo == correo:
                return solicitud
        raise RegistroError("No existe solicitud para ese correo")

    # ------------------------------------------------------------------
    # HU8: revisión de solicitudes por el administrador
    # ------------------------------------------------------------------

    def solicitudes_pendientes(self) -> list[SolicitudRegistro]:
        # Los investigadores de la UCO aparecen primero (HU1, criterio 4)
        pendientes = [s for s in self._solicitudes if s.estado == EstadoSolicitud.PENDIENTE]
        return sorted(pendientes, key=lambda s: s.prioridad, reverse=True)

    def aprobar(self, administrador: Administrador, solicitud: SolicitudRegistro) -> None:
        self._comprobar_puede_resolver(administrador, solicitud)
        solicitud.estado = EstadoSolicitud.APROBADA
        solicitud.investigador.validado = True

    def rechazar(self, administrador: Administrador, solicitud: SolicitudRegistro) -> None:
        self._comprobar_puede_resolver(administrador, solicitud)
        solicitud.estado = EstadoSolicitud.RECHAZADA
        solicitud.investigador.validado = False

    def _comprobar_puede_resolver(self, administrador: Administrador,
                                  solicitud: SolicitudRegistro) -> None:
        if not isinstance(administrador, Administrador):
            raise RegistroError("Solo un administrador puede revisar solicitudes")
        if solicitud.estado != EstadoSolicitud.PENDIENTE:
            raise RegistroError("La solicitud ya ha sido revisada")