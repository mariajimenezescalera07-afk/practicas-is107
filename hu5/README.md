## HU5 - Solicitud de supervisión de un técnico

### Historia de Usuario

**COMO** investigador,  
**QUIERO** solicitar un técnico,  
**PARA** realizar pruebas y experimentos que precisen supervisión.

### Criterios de validación

- Los investigadores, pertenezcan a la UCO o no, pueden solicitar supervisor.
- Al solicitar supervisión, el sistema muestra los supervisores disponibles durante el periodo reservado.
- El investigador puede seleccionar uno de los supervisores disponibles.
- Si únicamente queda un supervisor disponible y existe una solicitud de un investigador de la UCO y otra de un investigador externo, el supervisor se asignará al investigador de la UCO.
- El sistema informa cuando no existen supervisores disponibles para el periodo solicitado.

### Discusión

Al solicitar supervisión, el investigador visualiza una lista de supervisores disponibles para la franja horaria reservada y selecciona el supervisor que desea que le acompañe durante la realización de las pruebas o experimentos.

### Estructura del proyecto

src/
├── supervision_tecnico.py
└── main.py

tests/
└── test_supervision_tecnico.py