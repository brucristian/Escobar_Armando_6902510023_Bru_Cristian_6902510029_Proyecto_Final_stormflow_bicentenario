"""Conversión reproducible del libro original. Requiere openpyxl solo al convertir."""

import csv
from pathlib import Path


def convertir(origen, destino):
    """Convierte las hojas del libro original en los cinco CSV que necesita el
    simulador."""
    from openpyxl import load_workbook

    libro = load_workbook(origen, read_only=True, data_only=True)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)

    def guardar(nombre, campos, filas):
        """Escribe el encabezado y las filas de una tabla en la carpeta de
        destino."""
        with (destino / nombre).open("w", encoding="utf-8", newline="") as archivo:
            writer = csv.writer(archivo)
            writer.writerow(campos.split())
            writer.writerows(filas)

    def filas(hoja):
        """Recorre los valores de una hoja desde la segunda fila para omitir el
        encabezado."""
        return libro[hoja].iter_rows(min_row=2, values_only=True)

    tubos = [
        (r[8], r[0], r[1], r[9], r[3], r[4], r[5], r[6])
        for r in filas("Pipe(s)")
        if r[8] is not None
    ]
    guardar(
        "tuberias.csv",
        "id origen destino longitud diametro rugosidad pendiente capacidad",
        tubos,
    )
    for nombre, hoja in [("fuentes", "Source(s)"), ("descargas", "Sink(s)")]:
        guardar(
            nombre + ".csv", "id", ((r[0],) for r in filas(hoja) if r[0] is not None)
        )
    guardar("cuenca.csv", "coeficiente hectareas", filas("Drainage Basin"))
    nombres = [
        "Tiempo seco",
        "Lluvia ligera",
        "Lluvia moderada",
        "Lluvia fuerte",
        "Lluvia extrema",
    ]
    guardar(
        "escenarios.csv",
        "nombre intensidad",
        (
            (nombres[int(float(str(r[0]))) - 1], str(r[1]).split()[0])
            for r in filas("Precipitation Scenarios")
        ),
    )
    libro.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("libro")
    parser.add_argument("destino")
    args = parser.parse_args()
    convertir(args.libro, args.destino)
