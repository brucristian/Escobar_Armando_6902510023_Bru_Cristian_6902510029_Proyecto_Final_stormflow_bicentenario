"""Reglas académicas de entrada y viaje. Las áreas se expresan en hectáreas."""

import math


def area_por_fuente(cuenca, cantidad):
    """Divide el área total de la cuenca entre sus fuentes. En esta red, 388 ha
    entre 8 dan 48,5 ha por fuente."""
    if cantidad < 1:
        raise ValueError("Se necesita por lo menos una fuente")
    return cuenca.hectareas / cantidad


def aporte_por_fuente(cuenca, escenario, cantidad):
    """Calcula el aporte de una fuente en m³/s con el coeficiente de escorrentía,
    la intensidad en mm/h y el área en hectáreas."""
    # El método racional se aplica al área tributaria de una sola entrada.
    area = area_por_fuente(cuenca, cantidad)
    return 0.00278 * cuenca.coeficiente * escenario.intensidad * area


def retraso(tubo, paso):
    """Estima la velocidad con la capacidad y la sección del tubo. Redondea el
    tiempo de viaje hacia arriba a pasos enteros."""
    area = math.pi * tubo.diametro**2 / 4
    velocidad = tubo.capacidad / area
    return max(1, math.ceil(tubo.longitud / velocidad / paso))
