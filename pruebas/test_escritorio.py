import unittest, os, tempfile
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from main import iniciar, StormFlow, QFileDialog


class Escritorio(unittest.TestCase):
    def test_interfaz(self):
        """Verifica la selección, el reloj, los cinco escenarios, el render y la
        exportación desde la ventana."""
        app = iniciar()
        w = StormFlow()
        w.show()
        app.processEvents()
        self.assertEqual(w.sel, "P12")
        w.elegir("11")
        w.slider.setValue(23)
        self.assertAlmostEqual(w.hist[23], 68.59, places=2)
        self.assertEqual(w.hist[23], w.salida[23])
        self.assertEqual(w.e["pozos"]["11"][2], 0)
        w.grab()
        self.assertFalse(getattr(w.pieza, "fallo", False))
        w.slider.setValue(0)
        self.assertEqual(w.hist[0], 0)
        for i in range(5):
            w.combo.setCurrentIndex(i)
            w.slider.setValue(12)
            w.grab()
            self.assertLess(abs(w.e["error"]), 1e-5)
            if w.rows:
                w.saltar(0, 0)
                self.assertEqual(w.e["tiempo"], w.rows[0][3] * 60)
        w.busca.setText("9")
        w.buscar()
        w.grab()
        self.assertEqual(w.sel, "9")
        w.medida.setCurrentIndex(1)
        w.todo()
        w.grab()
        w.toggle()
        self.assertTrue(w.reloj.isActive())
        w.parar()
        with tempfile.TemporaryDirectory() as tmp:
            file = tmp + "/test.csv"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(file, "")):
                w.exportar()
            with open(file, encoding="utf-8-sig") as f:
                self.assertEqual(len(f.readlines()), len(w.rows) + 1)
        w.close()
