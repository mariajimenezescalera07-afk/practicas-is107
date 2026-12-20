"""
Catálogo de recursos y gestión de reservas.

Historias de usuario que cubre:
  HU3. Consulta de disponibilidad de los equipos
  HU6. Cancelación de reservas
  HU7. Notificaciones sobre el estado de las reservas
"""

from __future__ import annotations

from datetime import datetime

from modelos import (
    EstadoRecurso,
    Notificacion,
    Recurso,
    Reserva,
    ReservaError,
    TipoNotificacion,
    Usuario,
)

class Catalogo:
    """Catálogo de equipos y laboratorios que se pueden reservar."""
    # ------------------------------------------------------------------
    # HU2: consultar el catálogo de equipos y laboratorios
    # ------------------------------------------------------------------

    def listar_recursos(self) -> list[Recurso]:
        # Criterios 1, 2 y 5: todos los recursos, ordenados por tipo y nombre
        return sorted(self._recursos.values(), key=lambda r: (r.tipo.value, r.nombre.lower()))

    def listar_con_disponibilidad(self, momento: datetime) -> list[tuple[str, str, str, str]]:
        # Criterio 5: resumen claro de cada recurso con su estado en ese momento
        return [(r.codigo, r.tipo.value, r.nombre, r.estado(momento).value)
                for r in self.listar_recursos()]
                
    def __init__(self):
        self._recursos: dict[str, Recurso] = {}

    def anadir_recurso(self, recurso: Recurso) -> None:
        self._recursos[recurso.codigo] = recurso

    def obtener_recurso(self, codigo: str) -> Recurso:
        if codigo not in self._recursos:
            raise KeyError(f"No existe el recurso {codigo}")
        return self._recursos[codigo]

    # ------------------------------------------------------------------
    # HU3: disponibilidad y reservas
    # ------------------------------------------------------------------

    def listar_con_estado(self, momento: datetime) -> list[tuple[str, str, EstadoRecurso]]:
        return [(r.codigo, r.nombre, r.estado(momento)) for r in self._recursos.values()]

    def recursos_disponibles(self, inicio: datetime, fin: datetime | None = None) -> list[Recurso]:
        if fin is None:
            return [r for r in self._recursos.values() if r.estado(inicio) == EstadoRecurso.LIBRE]
        return [r for r in self._recursos.values() if r.esta_libre(inicio, fin)]

    def reservar(self, usuario: Usuario, codigo: str, inicio: datetime, fin: datetime) -> Reserva:
        if not usuario.puede_reservar():
            raise ReservaError("El usuario tiene que estar validado para reservar")
        if fin <= inicio:
            raise ReservaError("La hora de fin debe ser posterior a la de inicio")

        recurso = self.obtener_recurso(codigo)
        if recurso.averiado:
            raise ReservaError(f"{recurso.nombre} está fuera de servicio")
        if not recurso.esta_libre(inicio, fin):
            raise ReservaError(f"{recurso.nombre} ya está reservado en ese tramo horario")

        reserva = Reserva(usuario, recurso, inicio, fin)
        recurso.reservas.append(reserva)
        self._notificar(reserva, TipoNotificacion.CONFIRMADA)
        return reserva

    # ------------------------------------------------------------------
    # HU6: consultar y cancelar reservas
    # ------------------------------------------------------------------

    def reservas_de(self, usuario: Usuario, ahora: datetime) -> list[Reserva]:
        activas = []
        for recurso in self._recursos.values():
            for r in recurso.reservas:
                if r.usuario is usuario and r.fin > ahora:
                    activas.append(r)
        return activas

    def cancelar(self, usuario: Usuario, reserva: Reserva, ahora: datetime) -> None:
        self._comprobar_reserva_propia_y_vigente(usuario, reserva, ahora, "cancelar")
        reserva.recurso.reservas.remove(reserva)
        self._notificar(reserva, TipoNotificacion.CANCELADA)

    # ------------------------------------------------------------------
    # HU7: modificar reservas y notificaciones
    # ------------------------------------------------------------------

    def modificar(self, usuario: Usuario, reserva: Reserva,
                  nuevo_inicio: datetime, nuevo_fin: datetime, ahora: datetime) -> None:
        self._comprobar_reserva_propia_y_vigente(usuario, reserva, ahora, "modificar")
        if nuevo_fin <= nuevo_inicio:
            raise ReservaError("La hora de fin debe ser posterior a la de inicio")

        recurso = reserva.recurso
        recurso.reservas.remove(reserva)  # se quita para que no choque consigo misma
        if not recurso.esta_libre(nuevo_inicio, nuevo_fin):
            recurso.reservas.append(reserva)  # se deja como estaba
            raise ReservaError(f"{recurso.nombre} ya está reservado en ese tramo horario")

        reserva.inicio = nuevo_inicio
        reserva.fin = nuevo_fin
        recurso.reservas.append(reserva)
        self._notificar(reserva, TipoNotificacion.MODIFICADA)

    def notificaciones_de(self, usuario: Usuario) -> list[Notificacion]:
        return list(reversed(usuario.notificaciones))

    # ------------------------------------------------------------------
    # Métodos internos
    # ------------------------------------------------------------------

    def _comprobar_reserva_propia_y_vigente(self, usuario: Usuario, reserva: Reserva,
                                            ahora: datetime, accion: str) -> None:
        if reserva.usuario is not usuario:
            raise ReservaError(f"Solo puedes {accion} tus propias reservas")
        if reserva.fin <= ahora:
            raise ReservaError(f"No se puede {accion} una reserva que ya ha finalizado")

    def _notificar(self, reserva: Reserva, tipo: TipoNotificacion) -> None:
        aviso = Notificacion(tipo, reserva.recurso.nombre, reserva.inicio, reserva.fin)
        reserva.usuario.notificaciones.append(aviso)