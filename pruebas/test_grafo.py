import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from carga.lector_csv import cargar
from algoritmos.bfs import bfs
from algoritmos.dfs import dfs, camino

DATOS = Path(__file__).resolve().parents[1] / "datos"


class Red(unittest.TestCase):
    def test_adjacencia_y_descarga(self):
        """Comprueba las conexiones y que los recorridos permitan llegar al pozo
        de descarga."""
        datos = cargar(DATOS)
        red = datos.red
        self.assertEqual((len(red.pozos), len(red.tuberias)), (46, 59))
        pozo = red.indice_pozos.obtener("8")
        assert pozo is not None
        self.assertEqual({t.id for t in pozo.salidas}, {"P14", "P21"})
        for p in red.pozos:
            orden = bfs(red, p.id)
            padres = dfs(red, p.id)
            self.assertEqual(set(orden), set(padres))
            ruta = camino(padres, "31")
            self.assertEqual((ruta[0], ruta[-1]), (p.id, "31"))
            for a, b in zip(ruta, ruta[1:]):
                origen = red.indice_pozos.obtener(a)
                assert origen is not None
                self.assertIn(b, [t.destino for t in origen.salidas])

    def test_error_con_fila(self):
        """Verifica que la carga de un dato inválido indique la fila que originó
        el error."""
        with TemporaryDirectory() as temp:
            carpeta = Path(temp) / "datos"
            copytree(DATOS, carpeta)
            ruta = carpeta / "tuberias.csv"
            with ruta.open("a") as f:
                f.write("P1,1,C,1,1,1,1,1\n")
            with self.assertRaisesRegex(ValueError, "fila 61"):
                cargar(carpeta)

    def test_caudal_invalido(self):
        """Comprueba que el lector rechace una capacidad de tubería inválida."""
        with TemporaryDirectory() as temp:
            carpeta = Path(temp) / "datos"
            copytree(DATOS, carpeta)
            ruta = carpeta / "tuberias.csv"
            ruta.write_text(
                "id,origen,destino,longitud,diametro,rugosidad,pendiente,capacidad\nP1,1,C,1,1,1,1,nan\n"
            )
            with self.assertRaisesRegex(ValueError, "fila 2"):
                cargar(carpeta)
