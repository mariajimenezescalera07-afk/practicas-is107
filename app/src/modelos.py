"""
Modelo de clases común de la aplicación de reservas de equipos y laboratorios.

Reúne en un solo sitio las clases que antes estaban repetidas en cada historia
de usuario (HU1 a HU8), para que toda la aplicación trabaje con los mismos objetos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


# ---------------------------------------------------------------------------
# Errores
# ---------------------------------------------------------------------------

class ReservaError(Exception):
    """Error al reservar, cancelar o modificar una reserva."""


class RegistroError(Exception):
    """Error relacionado con el registro de investigadores."""


# ---------------------------------------------------------------------------
# Enumerados
# ---------------------------------------------------------------------------

class TipoRecurso(Enum):
    EQUIPO = "Equipo"
    LABORATORIO = "Laboratorio"


class EstadoRecurso(Enum):
    LIBRE = "Libre"
    RESERVADO = "Reservado"
    FUERA_DE_SERVICIO = "Fuera de servicio"


class EstadoSolicitud(Enum):
    PENDIENTE = "Pendiente"
    APROBADA = "Aprobada"
    RECHAZADA = "Rechazada"


class TipoNotificacion(Enum):
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"
    MODIFICADA = "Modificada"


# ---------------------------------------------------------------------------
# Usuarios
# ---------------------------------------------------------------------------

@dataclass
class Usuario:
    """Clase base de todas las personas que usan el sistema."""
    nombre: str
    correo: str
    validado: bool = False
    notificaciones: list = field(default_factory=list)

    def puede_reservar(self) -> bool:
        return self.validado


@dataclass
class Investigador(Usuario):
    """Investigador de la UCO o externo (HU1, HU5, HU6, HU7, HU8)."""

    def es_uco(self) -> bool:
        # Decisión del equipo: es de la UCO si su correo termina en @uco.es
        return self.correo.lower().endswith("@uco.es")

    @property
    def prioridad(self) -> int:
        # Los investigadores de la UCO tienen prioridad sobre los externos
        return 1 if self.es_uco() else 0


@dataclass
class Tecnico(Usuario):
    """Técnico de laboratorio: repara incidencias (HU4) y supervisa pruebas (HU5)."""
    disponible: bool = True


@dataclass
class Administrador(Usuario):
    """Administrador: aprueba o rechaza solicitudes de registro (HU8)."""


# ---------------------------------------------------------------------------
# Recursos y reservas
# ---------------------------------------------------------------------------

@dataclass
class Reserva:
    usuario: Usuario
    recurso: Recurso
    inicio: datetime
    fin: datetime
    supervisor: Tecnico | None = None

    def solapa_con(self, inicio: datetime, fin: datetime) -> bool:
        # Dos tramos se solapan si uno empieza antes de que acabe el otro
        return self.inicio < fin and inicio < self.fin


@dataclass
class Recurso:
    """Equipo o laboratorio que se puede reservar (HU2, HU3, HU4, HU6, HU7)."""
    codigo: str
    nombre: str
    tipo: TipoRecurso = TipoRecurso.EQUIPO
    descripcion: str = ""
    ubicacion: str = ""
    responsable: str = ""
    averiado: bool = False
    reservas: list = field(default_factory=list)

    def esta_libre(self, inicio: datetime, fin: datetime) -> bool:
        if self.averiado:
            return False
        return not any(r.solapa_con(inicio, fin) for r in self.reservas)

    def estado(self, momento: datetime) -> EstadoRecurso:
        if self.averiado:
            return EstadoRecurso.FUERA_DE_SERVICIO
        for r in self.reservas:
            if r.inicio <= momento < r.fin:
                return EstadoRecurso.RESERVADO
        return EstadoRecurso.LIBRE

    def informacion(self) -> dict:
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "tipo": self.tipo.value,
            "descripcion": self.descripcion,
            "ubicacion": self.ubicacion,
            "responsable": self.responsable,
            "disponible": "No" if self.averiado else "Sí",
        }


@dataclass
class Notificacion:
    """Aviso al investigador sobre el estado de una reserva (HU7)."""
    tipo: TipoNotificacion
    recurso: str
    inicio: datetime
    fin: datetime

    def texto(self) -> str:
        return (f"[{self.tipo.value}] {self.recurso} - {self.inicio:%d/%m/%Y} "
                f"de {self.inicio:%H:%M} a {self.fin:%H:%M}")


# ---------------------------------------------------------------------------
# Solicitudes e incidencias
# ---------------------------------------------------------------------------

@dataclass
class SolicitudRegistro:
    """Solicitud de alta de un investigador, pendiente de aprobación (HU1, HU8)."""
    investigador: Investigador
    estado: EstadoSolicitud = EstadoSolicitud.PENDIENTE

    @property
    def prioridad(self) -> int:
        return self.investigador.prioridad


@dataclass
class Incidencia:
    """Avería comunicada sobre un recurso (HU4)."""
    recurso: Recurso
    autor: Usuario
    descripcion: str
    resuelta: bool = False