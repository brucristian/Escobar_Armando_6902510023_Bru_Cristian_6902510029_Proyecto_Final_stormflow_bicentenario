"""Prepara series de tiempo para el visor y la tabla de sobrecargas."""

import csv
from typing import TypedDict, Any


class RedCalculada(TypedDict):
    puntos: dict[str, list[int]]
    rutas: dict[str, dict[str, list]]
    fuentes: tuple
    fin: tuple
    tubos: dict[str, dict[str, Any]]
    area: float
    total: float
    lluvia: int
    duracion: int
    paso: int
    escenarios: list[dict[str, Any]]


from dataclasses import asdict
from pathlib import Path

from algoritmos.bfs import bfs
from algoritmos.dfs import camino, dfs
from algoritmos.sobrecargas import resumir
from carga.lector_csv import cargar
from simulacion.motor import Motor
from simulacion.reglas import area_por_fuente

RAIZ = Path(__file__).resolve().parents[1]


def ejecutar(datos, escenario, lluvia, duracion, paso):
    """Ejecuta un escenario por intervalos y prepara sus series de pozos,
    tuberías y sobrecargas para la ventana."""
    motor = Motor(datos, escenario, paso, lluvia * 60)
    for _ in range(duracion * 60 // paso):
        motor.avanzar()
    # Un arreglo por instante evita repetir atributos fijos de la infraestructura.
    serie = []
    for e in motor.historial:
        serie.append(
            dict(
                tiempo=e.segundos,
                generado=e.generado,
                descargado=e.descargado,
                reserva=e.reserva,
                transito=e.transito,
                error=e.error_balance,
                pozos={k: [p.entrada, p.salida, p.reserva] for k, p in e.pozos.items()},
                tubos={
                    k: [t.caudal, t.uso_pct, t.demanda_pct, t.en_transito]
                    for k, t in e.tubos.items()
                },
                eventos=e.eventos,
            )
        )
    return dict(
        nombre=escenario.nombre,
        intensidad=escenario.intensidad,
        serie=serie,
        sobrecargas=resumir(motor),
        aporte=motor.aporte,
    )


def construir(lluvia=10, duracion=60, paso=60) -> RedCalculada:
    """Valida los tiempos, carga datos y coordenadas, calcula las rutas y reúne
    los resultados de los cinco escenarios."""
    if not (0 <= lluvia <= duracion <= 1440 and duracion > 0 and 1 <= paso <= 600):
        raise ValueError("Revisa los tiempos de lluvia y simulación.")
    if duracion * 60 % paso or duracion * 60 // paso > 1000:
        raise ValueError(
            "Elige un paso que divida el tiempo total en hasta 1000 intervalos."
        )
    datos = cargar(RAIZ / "datos")
    with (RAIZ / "recursos/ubicaciones.csv").open() as archivo:
        puntos = {r["id"]: [int(r["x"]), int(r["y"])] for r in csv.DictReader(archivo)}
    rutas: dict[str, dict[str, list]] = {}
    for pozo in datos.red.pozos:
        padres = dfs(datos.red, pozo.id)
        rutas[pozo.id] = dict(
            bfs=bfs(datos.red, pozo.id),
            dfs=list(padres),
            ruta=camino(padres, datos.descargas[0]),
        )
    return RedCalculada(
        puntos=puntos,
        rutas=rutas,
        fuentes=datos.fuentes,
        fin=datos.descargas,
        tubos={t.id: asdict(t) for t in datos.red.tuberias},
        area=area_por_fuente(datos.cuenca, len(datos.fuentes)),
        total=datos.cuenca.hectareas,
        lluvia=lluvia,
        duracion=duracion,
        paso=paso,
        escenarios=[
            ejecutar(datos, e, lluvia, duracion, paso) for e in datos.escenarios
        ],
    )
