# Sistema de reservas de equipos y laboratorios

Aplicación por consola que unifica las historias de usuario HU1 a HU8 del equipo 107.

## Cómo ejecutarla
```bash
cd app
python3 src/main.py                         # aplicación
python3 -m unittest discover -s tests -v    # 59 tests
```
Requiere Python 3.9 o superior. No necesita librerías externas.

## Estructura
| Archivo | Contenido | HU |
|---|---|---|
| `src/modelos.py` | Clases comunes: Usuario, Investigador, Tecnico, Administrador, Recurso, Reserva, Notificacion, SolicitudRegistro, Incidencia | Todas |
| `src/usuarios.py` | Registro de investigadores y aprobación de solicitudes | HU1, HU8 |
| `src/catalogo.py` | Catálogo, disponibilidad, reservas, cancelación y notificaciones | HU2, HU3, HU6, HU7 |
| `src/incidencias.py` | Averías y reparaciones | HU4 |
| `src/supervision.py` | Supervisión por técnicos | HU5 |
| `src/main.py` | Menú por consola con datos de ejemplo | Todas |

## Decisiones de diseño
- Un investigador es de la UCO si su correo termina en `@uco.es`. Los de la UCO tienen prioridad en las solicitudes de registro y en la asignación de supervisores.
- Equipos y laboratorios son la misma clase `Recurso`, diferenciados por su tipo.
- Las carpetas `hu1` a `hu8` contienen las versiones iniciales de cada historia, antes de unificarlas.