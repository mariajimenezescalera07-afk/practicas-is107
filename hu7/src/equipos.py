"""
HU3. Consulta de disponibilidad de los equipos

COMO investigador, QUIERO ver qué equipos están disponibles en cada momento,
PARA saber cuáles puedo reservar.

Criterios de validación:
  1. El sistema tiene que mostrar los equipos disponibles.
  2. Se tiene que poder ver si un equipo está libre, reservado o no disponible.
  3. El estado del equipo tiene que actualizarse cuando se haga una reserva.
  4. No se debe poder reservar un equipo que ya esté reservado en ese tramo horario.
  5. El usuario tiene que estar registrado y validado para poder hacer una reserva.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EstadoEquipo(Enum):
    LIBRE = "Libre"
    RESERVADO = "Reservado"
    FUERA_DE_SERVICIO = "Fuera de servicio"


class ReservaError(Exception):
    """Error al intentar hacer una reserva."""

# HU7: tipos de notificación sobre el estado de una reserva
class TipoNotificacion(Enum):
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"
    MODIFICADA = "Modificada"


@dataclass
class Notificacion:
    tipo: TipoNotificacion
    equipo: str
    inicio: datetime
    fin: datetime

    def texto(self) -> str:
        return f"[{self.tipo.value}] {self.equipo} - {self.inicio:%d/%m/%Y} de {self.inicio:%H:%M} a {self.fin:%H:%M}"


@dataclass
class Usuario:
    nombre: str
    registrado: bool = False
    validado: bool = False
    notificaciones: list = field(default_factory=list)

    def puede_reservar(self) -> bool:
        return self.registrado and self.validado


@dataclass
class Reserva:
    usuario: Usuario
    inicio: datetime
    fin: datetime
    equipo: "Equipo" = None

    def solapa_con(self, inicio: datetime, fin: datetime) -> bool:
        # Dos tramos se solapan si uno empieza antes de que acabe el otro
        return self.inicio < fin and inicio < self.fin


@dataclass
class Equipo:
    codigo: str
    nombre: str
    fuera_de_servicio: bool = False
    reservas: list = field(default_factory=list)

    def esta_libre(self, inicio: datetime, fin: datetime) -> bool:
        if self.fuera_de_servicio:
            return False
        return not any(r.solapa_con(inicio, fin) for r in self.reservas)

    def estado(self, momento: datetime | None = None) -> EstadoEquipo:
        """Estado del equipo en un momento dado (por defecto, ahora)."""
        if self.fuera_de_servicio:
            return EstadoEquipo.FUERA_DE_SERVICIO
        momento = momento or datetime.now()
        for r in self.reservas:
            if r.inicio <= momento < r.fin:
                return EstadoEquipo.RESERVADO
        return EstadoEquipo.LIBRE


class Catalogo:
    """Catálogo de equipos que el investigador consulta desde la web."""

    def __init__(self):
        self._equipos: dict[str, Equipo] = {}

    def anadir_equipo(self, equipo: Equipo) -> None:
        self._equipos[equipo.codigo] = equipo

    def obtener_equipo(self, codigo: str) -> Equipo:
        if codigo not in self._equipos:
            raise KeyError(f"No existe el equipo {codigo}")
        return self._equipos[codigo]

    # Criterio 2: ver nombre y estado de cada equipo
    def listar_con_estado(self, momento: datetime | None = None) -> list[tuple[str, str, EstadoEquipo]]:
        return [(e.codigo, e.nombre, e.estado(momento)) for e in self._equipos.values()]

    # Criterio 1: mostrar los equipos disponibles (en un momento o en un tramo)
    def equipos_disponibles(self, inicio: datetime | None = None, fin: datetime | None = None) -> list[Equipo]:
        if inicio is None:
            return [e for e in self._equipos.values() if e.estado() == EstadoEquipo.LIBRE]
        fin = fin or inicio
        if fin == inicio:
            return [e for e in self._equipos.values() if e.estado(inicio) == EstadoEquipo.LIBRE]
        return [e for e in self._equipos.values() if e.esta_libre(inicio, fin)]

    # Criterios 3, 4 y 5: reservar actualiza el estado, sin solapes y solo usuarios validados
    def reservar(self, usuario: Usuario, codigo: str, inicio: datetime, fin: datetime) -> Reserva:
        if not usuario.puede_reservar():
            raise ReservaError("El usuario tiene que estar registrado y validado para reservar")
        if fin <= inicio:
            raise ReservaError("La hora de fin debe ser posterior a la de inicio")

        equipo = self.obtener_equipo(codigo)
        if equipo.fuera_de_servicio:
            raise ReservaError(f"El equipo {equipo.nombre} está fuera de servicio")
        if not equipo.esta_libre(inicio, fin):
            raise ReservaError(f"El equipo {equipo.nombre} ya está reservado en ese tramo horario")

        reserva = Reserva(usuario, inicio, fin, equipo)
        equipo.reservas.append(reserva)
        self._notificar(reserva, TipoNotificacion.CONFIRMADA)
        return reserva

            # HU6 - Criterio 1: el investigador consulta sus reservas activas
    def reservas_de(self, usuario: Usuario, ahora: datetime) -> list[Reserva]:
        activas = []
        for equipo in self._equipos.values():
            for r in equipo.reservas:
                if r.usuario is usuario and r.fin > ahora:
                    activas.append(r)
        return activas

    # HU6 - Criterios 2, 3 y 4: cancelar una reserva propia y no finalizada
    def cancelar(self, usuario: Usuario, reserva: Reserva, ahora: datetime) -> None:
        if reserva.usuario is not usuario:
            raise ReservaError("Solo puedes cancelar tus propias reservas")        
        if reserva.fin <= ahora:
            raise ReservaError("No se puede cancelar una reserva que ya ha finalizado")
        reserva.equipo.reservas.remove(reserva)
        self._notificar(reserva, TipoNotificacion.CANCELADA)

    # HU7: se avisa al investigador cada vez que cambia el estado de su reserva
    def _notificar(self, reserva: Reserva, tipo: TipoNotificacion) -> None:
        aviso = Notificacion(tipo, reserva.equipo.nombre, reserva.inicio, reserva.fin)
        reserva.usuario.notificaciones.append(aviso)

    # HU7: el investigador consulta sus notificaciones (la más reciente primero)
    def notificaciones_de(self, usuario: Usuario) -> list[Notificacion]:
        return list(reversed(usuario.notificaciones))

        # HU7: modificar el horario de una reserva propia y no finalizada
    def modificar(self, usuario: Usuario, reserva: Reserva, nuevo_inicio: datetime, nuevo_fin: datetime, ahora: datetime) -> None:
        if reserva.usuario is not usuario:
            raise ReservaError("Solo puedes modificar tus propias reservas")
        if reserva.fin <= ahora:
            raise ReservaError("No se puede modificar una reserva que ya ha finalizado")
        if nuevo_fin <= nuevo_inicio:
            raise ReservaError("La hora de fin debe ser posterior a la de inicio")

        equipo = reserva.equipo
        equipo.reservas.remove(reserva)  # se quita para que no choque consigo misma
        if not equipo.esta_libre(nuevo_inicio, nuevo_fin):
            equipo.reservas.append(reserva)  # se deja como estaba
            raise ReservaError(f"El equipo {equipo.nombre} ya está reservado en ese tramo horario")

        reserva.inicio = nuevo_inicio
        reserva.fin = nuevo_fin
        equipo.reservas.append(reserva)
        self._notificar(reserva, TipoNotificacion.MODIFICADA)
