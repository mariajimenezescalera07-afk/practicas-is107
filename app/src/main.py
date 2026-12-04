"""
Aplicación de reservas de equipos y laboratorios (menú por consola).

Ejecutar desde la carpeta app:   python3 src/main.py
"""

from __future__ import annotations

from datetime import datetime

from catalogo import Catalogo
from incidencias import GestorIncidencias, IncidenciaError
from modelos import (
    Administrador, Investigador, RegistroError, Recurso, ReservaError,
    Tecnico, TipoRecurso, Usuario,
)
from supervision import GestorSupervision, SupervisionError
from usuarios import GestorUsuarios

ERRORES = (ReservaError, RegistroError, IncidenciaError, SupervisionError, KeyError, ValueError)


class Aplicacion:
    """Reúne todos los gestores y los datos de ejemplo."""

    def __init__(self):
        self.catalogo = Catalogo()
        self.usuarios = GestorUsuarios()
        self.incidencias = GestorIncidencias()
        self.supervision = GestorSupervision()
        self.personal: list[Usuario] = []
        self._cargar_datos_de_ejemplo()

    def _cargar_datos_de_ejemplo(self) -> None:
        for recurso in [
            Recurso("EQ01", "Microscopio electrónico", TipoRecurso.EQUIPO,
                    "Observación de muestras a alta resolución", "Edificio C3", "Dra. Ruiz"),
            Recurso("EQ02", "Espectrómetro de masas", TipoRecurso.EQUIPO,
                    "Análisis de la composición de muestras", "Edificio C3", "Dr. Pérez"),
            Recurso("EQ03", "Centrífuga", TipoRecurso.EQUIPO,
                    "Separación de muestras", "Edificio C2", "Dr. Pérez"),
            Recurso("LAB01", "Laboratorio de química", TipoRecurso.LABORATORIO,
                    "Laboratorio con campana de gases", "Edificio C2", "Dra. Ruiz"),
        ]:
            self.catalogo.anadir_recurso(recurso)

        ana = Investigador("Ana López", "ana@uco.es")
        luis = Investigador("Luis Gómez", "luis@gmail.com")
        pepe = Tecnico("Pepe Martín", "pepe@uco.es", validado=True)
        rosa = Tecnico("Rosa Díaz", "rosa@uco.es", validado=True)
        carmen = Administrador("Carmen Ortiz", "admin@uco.es", validado=True)
        for tecnico in (pepe, rosa):
            self.supervision.anadir_tecnico(tecnico)
        self.personal = [ana, luis, pepe, rosa, carmen]

        # Ana y Luis ya se registraron y el administrador los aprobó (HU1 y HU8)
        for investigador in (ana, luis):
            self.usuarios.registrar(investigador)
            self.usuarios.aprobar(carmen, self.usuarios.obtener_solicitud(investigador.correo))

        # Una solicitud pendiente para que el administrador tenga algo que revisar
        self.registrar(Investigador("Eva Ruiz", "eva@uco.es"))

    def registrar(self, investigador: Investigador) -> str:
        mensaje = self.usuarios.registrar(investigador)
        if investigador not in self.personal:
            self.personal.append(investigador)
        return mensaje


# ---------------------------------------------------------------------------
# Utilidades para pedir datos por teclado
# ---------------------------------------------------------------------------

def pedir(texto: str) -> str:
    return input(texto).strip()


def elegir(titulo: str, opciones: list, mostrar=str):
    """Muestra una lista numerada y devuelve el elemento elegido (o None si se cancela)."""
    if not opciones:
        print("  (no hay nada que mostrar)")
        return None
    print(titulo)
    for i, opcion in enumerate(opciones, start=1):
        print(f"  {i}. {mostrar(opcion)}")
    respuesta = pedir("Elige un número (Enter para volver): ")
    if respuesta.isdigit() and 1 <= int(respuesta) <= len(opciones):
        return opciones[int(respuesta) - 1]
    return None


def pedir_tramo() -> tuple[datetime, datetime]:
    try:
        dia = datetime.strptime(pedir("Día (dd/mm/aaaa): "), "%d/%m/%Y")
        inicio = datetime.strptime(pedir("Hora de inicio (hh:mm): "), "%H:%M")
        fin = datetime.strptime(pedir("Hora de fin (hh:mm): "), "%H:%M")
    except ValueError:
        raise ValueError("Formato no válido. Ejemplo: 15/12/2026 y 10:00")
    return (dia.replace(hour=inicio.hour, minute=inicio.minute),
            dia.replace(hour=fin.hour, minute=fin.minute))


def texto_reserva(reserva) -> str:
    supervisor = f" · supervisa {reserva.supervisor.nombre}" if reserva.supervisor else ""
    return (f"{reserva.recurso.nombre} - {reserva.inicio:%d/%m/%Y} "
            f"de {reserva.inicio:%H:%M} a {reserva.fin:%H:%M}{supervisor}")


def rol(usuario: Usuario) -> str:
    if isinstance(usuario, Administrador):
        return "Administrador"
    if isinstance(usuario, Tecnico):
        return "Técnico"
    origen = "UCO" if usuario.es_uco() else "externo"
    estado = "" if usuario.validado else ", pendiente de validar"
    return f"Investigador {origen}{estado}"


# ---------------------------------------------------------------------------
# Opciones del investigador
# ---------------------------------------------------------------------------

def ver_catalogo(app: Aplicacion, usuario: Usuario) -> None:  # HU2
    print(f"\n{'Código':<7}{'Tipo':<13}{'Nombre':<28}Estado ahora")
    for codigo, tipo, nombre, estado in app.catalogo.listar_con_disponibilidad(datetime.now()):
        print(f"{codigo:<7}{tipo:<13}{nombre:<28}{estado}")


def ver_ficha(app: Aplicacion, usuario: Usuario) -> None:  # HU2
    recurso = elegir("\n¿Qué recurso quieres consultar?", app.catalogo.listar_recursos(),
                     lambda r: f"{r.codigo} - {r.nombre}")
    if recurso:
        print()
        for campo, valor in recurso.informacion().items():
            print(f"  {campo.capitalize():<12} {valor}")


def reservar(app: Aplicacion, usuario: Usuario) -> None:  # HU3
    if not usuario.puede_reservar():
        raise ReservaError("Tu solicitud de registro aún no ha sido aprobada por un administrador")
    inicio, fin = pedir_tramo()
    libres = app.catalogo.recursos_disponibles(inicio, fin)
    recurso = elegir("\nRecursos libres en ese tramo:", libres, lambda r: f"{r.codigo} - {r.nombre}")
    if recurso:
        reserva = app.catalogo.reservar(usuario, recurso.codigo, inicio, fin)
        print(f"✅ Reserva confirmada: {texto_reserva(reserva)}")


def cancelar(app: Aplicacion, usuario: Usuario) -> None:  # HU6
    reserva = elegir("\nTus reservas activas:", app.catalogo.reservas_de(usuario, datetime.now()),
                     texto_reserva)
    if reserva and pedir("¿Seguro que quieres cancelarla? (s/n): ").lower() == "s":
        app.catalogo.cancelar(usuario, reserva, datetime.now())
        print("✅ Reserva cancelada correctamente.")
    elif reserva:
        print("Cancelación anulada. La reserva se mantiene.")


def modificar(app: Aplicacion, usuario: Usuario) -> None:  # HU7
    reserva = elegir("\n¿Qué reserva quieres modificar?",
                     app.catalogo.reservas_de(usuario, datetime.now()), texto_reserva)
    if reserva:
        print("Nuevo horario:")
        inicio, fin = pedir_tramo()
        app.catalogo.modificar(usuario, reserva, inicio, fin, datetime.now())
        print(f"✅ Reserva modificada: {texto_reserva(reserva)}")


def pedir_supervisor(app: Aplicacion, usuario: Usuario) -> None:  # HU5
    sin_supervisor = [r for r in app.catalogo.reservas_de(usuario, datetime.now()) if not r.supervisor]
    reserva = elegir("\n¿Para qué reserva necesitas supervisión?", sin_supervisor, texto_reserva)
    if reserva:
        libres = app.supervision.disponibles(reserva.inicio, reserva.fin)
        if not libres:
            raise SupervisionError("No hay supervisores disponibles para ese periodo")
        tecnico = elegir("\nSupervisores disponibles:", libres, lambda t: t.nombre)
        if tecnico:
            app.supervision.solicitar(usuario, reserva, tecnico)
            print(f"✅ {tecnico.nombre} supervisará tu reserva.")


def poner_incidencia(app: Aplicacion, usuario: Usuario) -> None:  # HU4
    recurso = elegir("\n¿Qué recurso tiene el problema?", app.catalogo.listar_recursos(),
                     lambda r: f"{r.codigo} - {r.nombre}")
    if recurso:
        app.incidencias.registrar(usuario, recurso, pedir("Describe el problema: "))
        print(f"✅ Incidencia registrada. {recurso.nombre} queda fuera de servicio.")


def ver_notificaciones(app: Aplicacion, usuario: Usuario) -> None:  # HU7
    avisos = app.catalogo.notificaciones_de(usuario)
    print("\n🔔 Tus notificaciones (la más reciente primero):")
    if not avisos:
        print("  (no tienes notificaciones)")
    for aviso in avisos:
        print(f"  {aviso.texto()}")


# ---------------------------------------------------------------------------
# Opciones del técnico y del administrador
# ---------------------------------------------------------------------------

def ver_averiados(app: Aplicacion, usuario: Usuario) -> None:  # HU4
    averiados = app.incidencias.averiados(usuario)
    print("\nRecursos averiados:")
    if not averiados:
        print("  (no hay ninguno)")
    for recurso in averiados:
        print(f"  {recurso.codigo} - {recurso.nombre}")
        for incidencia in app.incidencias.incidencias_de(usuario, recurso):
            print(f"      · {incidencia.descripcion} (avisó {incidencia.autor.nombre})")


def reparar(app: Aplicacion, usuario: Usuario) -> None:  # HU4
    recurso = elegir("\n¿Qué recurso has reparado?", app.incidencias.averiados(usuario),
                     lambda r: f"{r.codigo} - {r.nombre}")
    if recurso:
        app.incidencias.reparar(usuario, recurso)
        print(f"✅ {recurso.nombre} vuelve a estar disponible.")


def revisar_solicitudes(app: Aplicacion, usuario: Usuario) -> None:  # HU8
    solicitud = elegir("\nSolicitudes pendientes (UCO primero):", app.usuarios.solicitudes_pendientes(),
                       lambda s: f"{s.investigador.nombre} <{s.investigador.correo}> "
                                 f"{'· UCO' if s.investigador.es_uco() else '· externo'}")
    if solicitud:
        if pedir("¿Aprobar (a) o rechazar (r)?: ").lower() == "a":
            app.usuarios.aprobar(usuario, solicitud)
            print(f"✅ {solicitud.investigador.nombre} ya puede reservar.")
        else:
            app.usuarios.rechazar(usuario, solicitud)
            print(f"Solicitud de {solicitud.investigador.nombre} rechazada.")


MENUS = {
    Investigador: [
        ("Ver catálogo de equipos y laboratorios", ver_catalogo),
        ("Ver la ficha de un recurso", ver_ficha),
        ("Reservar un recurso", reservar),
        ("Ver y cancelar mis reservas", cancelar),
        ("Modificar una reserva", modificar),
        ("Pedir supervisión de un técnico", pedir_supervisor),
        ("Poner una incidencia", poner_incidencia),
        ("Ver mis notificaciones", ver_notificaciones),
    ],
    Tecnico: [
        ("Ver recursos averiados", ver_averiados),
        ("Marcar un recurso como reparado", reparar),
        ("Poner una incidencia", poner_incidencia),
        ("Ver catálogo de equipos y laboratorios", ver_catalogo),
    ],
    Administrador: [
        ("Revisar solicitudes de registro", revisar_solicitudes),
        ("Ver catálogo de equipos y laboratorios", ver_catalogo),
    ],
}


# ---------------------------------------------------------------------------
# Bucle principal
# ---------------------------------------------------------------------------

def menu_usuario(app: Aplicacion, usuario: Usuario) -> None:
    opciones = MENUS[type(usuario)]
    while True:
        print(f"\n===== {usuario.nombre} ({rol(usuario)}) =====")
        for i, (texto, _) in enumerate(opciones, start=1):
            print(f"  {i}. {texto}")
        print("  0. Cerrar sesión")
        respuesta = pedir("Opción: ")
        if respuesta == "0":
            return
        if not (respuesta.isdigit() and 1 <= int(respuesta) <= len(opciones)):
            print("Opción no válida.")
            continue
        try:
            opciones[int(respuesta) - 1][1](app, usuario)
        except ERRORES as error:
            print(f"❌ {error}")


def registrarse(app: Aplicacion) -> None:  # HU1
    nombre = pedir("Nombre y apellidos: ")
    correo = pedir("Correo electrónico: ").lower()
    if not nombre or "@" not in correo:
        print("❌ Nombre o correo no válidos.")
        return
    existente = next((u for u in app.personal if u.correo == correo), None)
    print(app.registrar(existente or Investigador(nombre, correo)))


def main() -> None:
    app = Aplicacion()
    print("Bienvenido/a al sistema de reservas de equipos y laboratorios")
    while True:
        print("\n===== INICIO =====")
        for i, usuario in enumerate(app.personal, start=1):
            print(f"  {i}. Entrar como {usuario.nombre} ({rol(usuario)})")
        print("  R. Registrarme como investigador")
        print("  0. Salir")
        respuesta = pedir("Opción: ").upper()
        if respuesta == "0":
            print("¡Hasta pronto!")
            return
        if respuesta == "R":
            registrarse(app)
        elif respuesta.isdigit() and 1 <= int(respuesta) <= len(app.personal):
            menu_usuario(app, app.personal[int(respuesta) - 1])
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()