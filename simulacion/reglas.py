"""Reglas académicas de entrada y viaje. Las áreas se expresan en hectáreas."""

import math


def area_por_fuente(cuenca, cantidad):
    """Reparto uniforme recomendado: 388 ha / 8 entradas = 48,5 ha por fuente."""
    if cantidad < 1:
        raise ValueError("Se necesita por lo menos una fuente")
    return cuenca.hectareas / cantidad


def aporte_por_fuente(cuenca, escenario, cantidad):
    # El método racional se aplica al área tributaria de una sola entrada.
    area = area_por_fuente(cuenca, cantidad)
    return 0.00278 * cuenca.coeficiente * escenario.intensidad * area


def retraso(tubo, paso):
    """Número entero de intervalos de viaje, con un mínimo de un paso."""
    area = math.pi * tubo.diametro**2 / 4
    velocidad = tubo.capacidad / area
    return max(1, math.ceil(tubo.longitud / velocidad / paso))
