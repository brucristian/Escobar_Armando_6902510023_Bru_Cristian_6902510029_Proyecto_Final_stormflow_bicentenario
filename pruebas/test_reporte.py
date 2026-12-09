import csv
import tempfile
import unittest
from pathlib import Path

from carga.lector_csv import cargar
from pruebas.test_grafo import DATOS
from reportes.exportador_csv import exportar
from simulacion.motor import Motor


class Reporte(unittest.TestCase):
    def test_consulta_y_balance_al_exportar(self):
        """Verifica que el archivo exportado incluya la consulta registrada y los
        datos de balance."""
        datos = cargar(DATOS)
        motor = Motor(datos, datos.escenarios[2])
        estado = motor.avanzar()
        with tempfile.TemporaryDirectory() as temp:
            ruta = Path(temp) / "reporte.csv"
            exportar(ruta, motor, [(60, "pozo", "9")])
            with ruta.open(encoding="utf-8-sig", newline="") as f:
                filas = list(csv.DictReader(f, delimiter=";"))
        consulta = filas[-1]
        self.assertEqual(
            (consulta["tiempo_s"], consulta["id"], consulta["evento"]),
            ("60", "9", "Clic en pozo"),
        )
        fila = next(
            r for r in filas if r["tipo"] == "balance" and r["tiempo_s"] == "60"
        )
        self.assertAlmostEqual(float(fila["generado_m3"]), estado.generado)
