from supervision_tecnico import (
    SistemaSupervision,
    Investigador,
    Supervisor
)


def main():

    sistema = SistemaSupervision()

    sistema.agregar_supervisor(
        Supervisor("Pedro Ruiz")
    )

    sistema.agregar_supervisor(
        Supervisor("Laura Gómez")
    )

    investigador_uco = Investigador(
        "Ana López",
        True
    )

    investigador_externo = Investigador(
        "John Smith",
        False
    )

    print("SUPERVISORES DISPONIBLES")

    for supervisor in sistema.supervisores_disponibles():
        print(supervisor.nombre)

    print()

    print(
        sistema.solicitar_supervision(
            investigador_uco,
            "Pedro Ruiz"
        )
    )

    print()

    print("Disponibles ahora:")

    for supervisor in sistema.supervisores_disponibles():
        print(supervisor.nombre)


if __name__ == "__main__":
    main()