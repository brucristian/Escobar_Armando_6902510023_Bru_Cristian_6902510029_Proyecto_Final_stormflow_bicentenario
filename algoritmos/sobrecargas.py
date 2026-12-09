"""Filas de sobrecarga por conducción para la tabla y la exportación."""


def resumir(motor):
    """Agrupa las muestras con demanda superior al 100 % por tramo. La duración
    suma todos los intervalos afectados."""
    filas = []
    for tubo in motor.datos.red.tuberias:
        muestras = [(e.segundos, e.tubos[tubo.id]) for e in motor.historial]
        excesos = [(s, t) for s, t in muestras if t.demanda_pct > 100 + 1e-7]
        if not excesos:
            continue
        instante, pico = max(excesos, key=lambda par: par[1].demanda_pct)
        filas.append(
            dict(
                id=tubo.id,
                inicio=excesos[0][0],
                pico=instante,
                duracion=len(excesos) * motor.paso,
                demanda=pico.demanda_pct,
                capacidad=tubo.capacidad,
                admitido=pico.caudal,
            )
        )
    return sorted(filas, key=lambda f: -f["demanda"])
