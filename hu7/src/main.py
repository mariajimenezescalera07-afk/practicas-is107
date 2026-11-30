"""Demo por consola de la HU7: notificaciones sobre el estado de las reservas."""

from datetime import datetime, timedelta

from equipos import Catalogo, Equipo, ReservaError, Usuario


def mostrar_notificaciones(catalogo: Catalogo, usuario: Usuario) -> None:
    print(f"\n🔔 Notificaciones de {usuario.nombre} (la más reciente primero):")
    avisos = catalogo.notificaciones_de(usuario)
    if not avisos:
        print("  (no tienes notificaciones)")
    for aviso in avisos:
        print(f"  {aviso.texto()}")


def main() -> None:
    catalogo = Catalogo()
    catalogo.anadir_equipo(Equipo("EQ01", "Microscopio electrónico"))
    catalogo.anadir_equipo(Equipo("EQ02", "Espectrómetro de masas"))

    ahora = datetime.now()
    manana = (ahora + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    ana = Usuario("Ana", registrado=True, validado=True)
    luis = Usuario("Luis", registrado=True, validado=True)

    print("1) Ana reserva el microscopio y el espectrómetro...")
    microscopio = catalogo.reservar(ana, "EQ01", manana, manana + timedelta(hours=2))
    espectrometro = catalogo.reservar(ana, "EQ02", manana + timedelta(days=1), manana + timedelta(days=1, hours=2))
    mostrar_notificaciones(catalogo, ana)

    print("\n2) Ana retrasa la reserva del microscopio una hora...")
    catalogo.modificar(ana, microscopio, manana + timedelta(hours=1), manana + timedelta(hours=3), ahora)
    mostrar_notificaciones(catalogo, ana)

    print("\n3) Ana cancela la reserva del espectrómetro...")
    catalogo.cancelar(ana, espectrometro, ahora)
    mostrar_notificaciones(catalogo, ana)

    print("\n4) Luis intenta reservar el microscopio en un tramo ocupado...")
    try:
        catalogo.reservar(luis, "EQ01", manana + timedelta(hours=2), manana + timedelta(hours=4))
    except ReservaError as error:
        print(f"  ❌ {error}")
    mostrar_notificaciones(catalogo, luis)


if __name__ == "__main__":
    main()