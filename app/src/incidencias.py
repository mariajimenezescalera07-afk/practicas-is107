"""
Gestión de incidencias (averías) de los recursos.

Historia de usuario que cubre:
  HU4. Investigadores y técnicos pueden poner incidencias
"""

from __future__ import annotations

from modelos import Incidencia, Investigador, Recurso, Tecnico, Usuario


class IncidenciaError(Exception):
    """Error al registrar, consultar o resolver una incidencia."""


class GestorIncidencias:
    """Registra averías y permite a los técnicos repararlas."""

    def __init__(self):
        self._incidencias: list[Incidencia] = []

    def registrar(self, usuario: Usuario, recurso: Recurso, descripcion: str) -> Incidencia:
        # Criterio: todos pueden poner incidencias, sean investigadores o técnicos
        if not isinstance(usuario, (Investigador, Tecnico)):
            raise IncidenciaError("Solo investigadores y técnicos pueden poner incidencias")
        # Discusión: se pide una pequeña descripción para agilizar la reparación
        if not descripcion.strip():
            raise IncidenciaError("Hay que describir el problema")

        incidencia = Incidencia(recurso, usuario, descripcion.strip())
        self._incidencias.append(incidencia)
        recurso.averiado = True  # deja de poder reservarse
        return incidencia

    def averiados(self, usuario: Usuario) -> list[Recurso]:
        # Discusión: los investigadores no tienen acceso al listado de averiados
        self._comprobar_tecnico(usuario)
        recursos = []
        for incidencia in self._incidencias:
            if not incidencia.resuelta and incidencia.recurso not in recursos:
                recursos.append(incidencia.recurso)
        return recursos

    def incidencias_de(self, usuario: Usuario, recurso: Recurso) -> list[Incidencia]:
        self._comprobar_tecnico(usuario)
        return [i for i in self._incidencias if i.recurso is recurso and not i.resuelta]

    def reparar(self, tecnico: Usuario, recurso: Recurso) -> None:
        # Criterio: una vez resuelto, el recurso vuelve a aparecer como disponible
        self._comprobar_tecnico(tecnico)
        for incidencia in self._incidencias:
            if incidencia.recurso is recurso:
                incidencia.resuelta = True
        recurso.averiado = False

    def _comprobar_tecnico(self, usuario: Usuario) -> None:
        if not isinstance(usuario, Tecnico):
            raise IncidenciaError("Solo los técnicos pueden gestionar las incidencias")