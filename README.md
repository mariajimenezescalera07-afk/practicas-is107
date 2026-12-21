
# Prácticas de Ingeniería del Software

**Equipo 107** – Universidad de Córdoba

## Integrantes
* Irene Albendín Marín
* Patricia Bocero Padilla
* Paula Qixi Calderón Pérez
* María Jiménez Escalera

## Prácticas
1. P2: Requisitos, historias de usuario y casos de uso
2. P3: Control de versiones con *Git*
3. Prueba de ramas

# SG-CICT: Sistema de reservas de equipos y laboratorios

**Grupo 107 · UNITECH** · Ingeniería del Software · Universidad de Córdoba · Curso 2026/27

## Integrantes
* Irene Albendín Marín
* Patricia Bocero Padilla
* Paula Qixi Calderón Pérez
* María Jiménez Escalera

## Enlaces
* **Vídeo tutorial:** (https://youtu.be/-yQLv3OlebU?si=wDMGXUE1uBQTpFar)
* **Tablero YouTrack:** https://patriciabocero.youtrack.cloud
* Manual técnico y Manual de usuario: entregados en Moodle (PDF)

## Cómo ejecutar la aplicación
Requiere Python 3.9 o superior (no necesita instalar nada más).
```bash
cd app
python3 src/main.py                         # aplicación
python3 -m unittest discover -s tests -v    # 59 pruebas unitarias
```

## Estructura del repositorio
| Carpeta | Contenido |
|---|---|
| `app/` | Aplicación final con todas las historias (HU1–HU8) y sus pruebas |
| `hu1/` … `hu8/` | Versiones iniciales de cada historia, desarrolladas por separado |

## Historias de usuario
| HU | Descripción | Responsable |
|---|---|---|
| HU1 | Registrarse como investigador | Irene |
| HU2 | Consultar el catálogo | Patricia |
| HU3 | Disponibilidad y reservas | María |
| HU4 | Incidencias | Paula |
| HU5 | Supervisión de un técnico | Irene |
| HU6 | Cancelar reservas | María |
| HU7 | Notificaciones | María |
| HU8 | Revisar solicitudes de registro | Paula |
