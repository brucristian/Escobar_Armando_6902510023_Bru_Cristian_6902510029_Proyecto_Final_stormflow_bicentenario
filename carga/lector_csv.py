import csv
import math
from pathlib import Path
from dataclasses import dataclass

from estructuras.grafo import Grafo
from modelo.cuenca import Cuenca
from modelo.tuberia import Tuberia
from modelo.escenario import Escenario


@dataclass
class Datos:
    red: Grafo
    fuentes: tuple
    descargas: tuple
    cuenca: Cuenca
    escenarios: tuple


def numero(texto, minimo=0, cero=False):
    valor = float(texto)
    if not math.isfinite(valor) or valor < minimo or (not cero and valor == minimo):
        raise ValueError(f"valor fuera de rango: {texto}")
    return valor


def cargar(carpeta):
    def leer(nombre, convertir):
        ruta = Path(carpeta) / (nombre + '.csv')
        with ruta.open(encoding='utf-8-sig', newline='') as origen:
            resultado = []
            for fila, datos in enumerate(csv.DictReader(origen), 2):
                try:
                    resultado.append(convertir({k: v.strip() for k, v in datos.items()}))
                except (KeyError, TypeError, AttributeError, ValueError) as error:
                    raise ValueError(f"{ruta.name}, fila {fila}: {error}") from error
            if not resultado:
                raise ValueError(f"{ruta.name} está vacío")
            return resultado

    red = Grafo()

    def conectar(r):
        if not all(r[k] for k in ('id', 'origen', 'destino')):
            raise ValueError('Falta un identificador')
        red.conectar(Tuberia(r['id'], r['origen'], r['destino'],
                             *(numero(r[k]) for k in ('longitud', 'diametro', 'rugosidad',
                                                       'pendiente', 'capacidad'))))
    leer('tuberias', conectar)

    def extremos(nombre):
        claves = leer(nombre, lambda r: r['id'])
        if len(set(claves)) != len(claves) or any(not red.indice_pozos.obtener(k) for k in claves):
            raise ValueError(f'{nombre}.csv contiene nodos repetidos o desconocidos')
        return tuple(claves)

    fuentes, descargas = extremos('fuentes'), extremos('descargas')
    if set(fuentes) & set(descargas):
        raise ValueError('Una fuente también figura como descarga')
    if set(descargas) != {p.id for p in red.pozos if not p.salidas}:
        raise ValueError('Las descargas deben coincidir con los nodos terminales')
    cuencas = leer('cuenca', lambda r: Cuenca(numero(r['coeficiente'], cero=True), numero(r['hectareas'])))
    if len(cuencas) != 1 or cuencas[0].coeficiente > 1:
        raise ValueError('Se requiere una cuenca con coeficiente entre 0 y 1')
    escenarios = leer('escenarios', lambda r: Escenario(r['nombre'], numero(r['intensidad'], cero=True)))
    if any(not e.nombre for e in escenarios) or len({e.nombre for e in escenarios}) != len(escenarios):
        raise ValueError('Los nombres de escenarios deben ser únicos y tener contenido')
    return Datos(red, fuentes, descargas, cuencas[0], tuple(escenarios))
