import math


def aporte_por_fuente(cuenca, escenario, cantidad):
    # El Excel aporta 388 ha para la cuenca completa. En ausencia de subcuencas,
    # se reparte una sola escorrentía entre las ocho entradas (12,5 % cada una).
    return 0.00278 * cuenca.coeficiente * escenario.intensidad * cuenca.hectareas / cantidad


def retraso(tubo, paso):
    # Velocidad media de referencia a sección llena, derivada de la Q suministrada.
    area = math.pi * tubo.diametro ** 2 / 4
    velocidad = tubo.capacidad / area
    return max(1, math.ceil(tubo.longitud / velocidad / paso))
