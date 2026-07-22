from services.router_ia import clasificar_intencion


def decidir(pregunta):

    return clasificar_intencion(
        pregunta
    )
