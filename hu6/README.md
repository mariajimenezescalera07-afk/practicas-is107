# HU6. Cancelación de reservas de equipos

> COMO investigador, QUIERO cancelar una reserva que haya realizado, PARA liberar el equipo o laboratorio cuando ya no necesite utilizarlo.

**Responsable:** María Jiménez Escalera
**Lenguaje:** Python 3.9+

## Estructura

* `src/equipos.py` – Lógica: `Equipo`, `Usuario`, `Reserva`, `Catalogo` (parte de la HU3, ampliada con `reservas_de()` y `cancelar()`).
* `src/main.py` – Demo por consola de la cancelación con confirmación.
* `tests/test_cancelacion.py` – Tests de los criterios de validación de la HU6.
* `tests/test_equipos.py` – Tests heredados de la HU3 (siguen pasando).

## Cómo ejecutarlo

```bash
cd hu6
python3 src/main.py                         # demo
python3 -m unittest discover -s tests -v    # tests
```

## Criterios de validación

| Criterio | Dónde se cumple | Test |
|---|---|---|
| El investigador puede consultar sus reservas activas | `Catalogo.reservas_de()` | `test_consultar_reservas_activas` |
| El investigador puede cancelar sus propias reservas | `Catalogo.cancelar()` | `test_cancelar_libera_el_equipo`, `test_no_cancelar_reserva_ajena` |
| El sistema solicita confirmación antes de cancelar | `main.py` | Prueba manual |
| Se muestra un mensaje al completar la cancelación | `main.py` | Prueba manual |
| La disponibilidad se actualiza tras la cancelación | `Catalogo.cancelar()` + `Equipo.esta_libre()` | `test_cancelar_libera_el_equipo` |
| No se permite cancelar una reserva finalizada | `Catalogo.cancelar()` | `test_no_cancelar_reserva_finalizada` |

## Pendiente

* Los laboratorios (HU2) se integrarán al unificar el código de todas las HU.