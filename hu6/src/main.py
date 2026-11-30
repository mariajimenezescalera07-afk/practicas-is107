"""Demo por consola de la HU6: cancelación de reservas de equipos."""

from datetime import datetime, timedelta

from equipos import Catalogo, Equipo, ReservaError, Usuario


def mostrar_reservas(catalogo: Catalogo, usuario: Usuario, ahora: datetime) -> list:
    reservas = catalogo.reservas_de(usuario, ahora)
    print(f"\nReservas activas de {usuario.nombre}:")
    if not reservas:
        print("  (no tienes reservas activas)")
    for i, r in enumerate(reservas, start=1):
        print(f"  {i}. {r.equipo.nombre}  {r.inicio:%d/%m %H:%M} - {r.fin:%H:%M}")
    return reservas


def main() -> None:
    catalogo = Catalogo()
    catalogo.anadir_equipo(Equipo("EQ01", "Microscopio electrónico"))
    catalogo.anadir_equipo(Equipo("EQ02", "Espectrómetro de masas"))

    ahora = datetime.now().replace(minute=0, second=0, microsecond=0)
    ana = Usuario("Ana", registrado=True, validado=True)
    catalogo.reservar(ana, "EQ01", ahora + timedelta(hours=1), ahora + timedelta(hours=3))
    catalogo.reservar(ana, "EQ02", ahora + timedelta(days=1), ahora + timedelta(days=1, hours=2))

    reservas = mostrar_reservas(catalogo, ana, ahora)
    if not reservas:
        return

    opcion = input("\n¿Qué reserva quieres cancelar? (número): ")
    if not opcion.isdigit() or not 1 <= int(opcion) <= len(reservas):
        print("Opción no válida.")
        return
    reserva = reservas[int(opcion) - 1]

    # Criterio: el sistema solicita confirmación antes de cancelar
    confirmar = input(f"¿Seguro que quieres cancelar la reserva de {reserva.equipo.nombre}? (s/n): ")
    if confirmar.lower() != "s":
        print("Cancelación anulada. La reserva se mantiene.")
        return

    try:
        catalogo.cancelar(ana, reserva, ahora)
        # Criterio: se muestra un mensaje cuando se ha completado
        print("✅ Reserva cancelada correctamente.")
    except ReservaError as error:
        print(f"❌ No se pudo cancelar: {error}")

    mostrar_reservas(catalogo, ana, ahora)


if __name__ == "__main__":
    main()