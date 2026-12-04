# HU7. Notificaciones sobre el estado de las reservas

> COMO investigador, QUIERO recibir notificaciones sobre el estado de mis reservas, PARA conocer si se han confirmado, cancelado o modificado.

**Responsable:** María Jiménez Escalera
**Lenguaje:** Python 3.9+

## Estructura

* `src/equipos.py` – Parte de la HU6. Añade `TipoNotificacion`, `Notificacion`, `Catalogo.modificar()`, `Catalogo._notificar()` y `Catalogo.notificaciones_de()`.
* `src/main.py` – Demo por consola de las notificaciones.
* `tests/test_notificaciones.py` – Tests de los criterios de validación de la HU7.
* `tests/test_cancelacion.py` y `tests/test_equipos.py` – Tests heredados de HU6 y HU3 (siguen pasando).

## Cómo ejecutarlo

```bash
cd hu7
python3 src/main.py                         # demo
python3 -m unittest discover -s tests -v    # tests
```

## Criterios de validación

| Criterio | Dónde se cumple | Test |
|---|---|---|
| Se informa cuando una reserva se confirma | `Catalogo.reservar()` → `_notificar()` | `test_notifica_al_confirmar` |
| Se informa cuando una reserva se cancela | `Catalogo.cancelar()` → `_notificar()` | `test_notifica_al_cancelar` |
| Se informa cuando una reserva se modifica | `Catalogo.modificar()` → `_notificar()` | `test_notifica_al_modificar` |
| La notificación identifica la reserva (recurso, fecha y franja) | `Notificacion`, `Notificacion.texto()` | `test_notificacion_identifica_la_reserva` |
| Se actualizan cuando cambia el estado | cada cambio genera un aviso nuevo | `test_modificar_a_tramo_ocupado_no_notifica` |
| Se consultan de forma clara y organizada | `Catalogo.notificaciones_de()` (la más reciente primero) | `test_notifica_al_cancelar`, `test_notifica_al_modificar` |