"""Prueba de interacción real de Tk. Se omite cuando no hay pantalla."""
import tkinter as tk
import unittest
from gui.ventana_principal import Ventana


class Interfaz(unittest.TestCase):
    def test_clic_animacion_historial_y_reporte(self):
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest('Se necesita una pantalla para verificar el clic')
        self.addCleanup(root.destroy)
        root.report_callback_exception = lambda t,e,tb: self.fail(str(e))
        app = Ventana(root)
        root.update()
        mapa = app.mapa
        x,y = map(round,mapa.punto('8'))
        mapa.event_generate('<ButtonPress-1>',x=x,y=y)
        mapa.event_generate('<ButtonRelease-1>',x=x,y=y)
        root.update()
        self.assertEqual(app.seleccion,('pozo','8'))
        self.assertEqual(app.consultas,[(720,'pozo','8')])
        self.assertGreater(app.inspector.estado.pozos['8'].entrada,0)
        self.assertIn('P21',app.inspector.cifras.cget('text'))
        def fotograma(fase):
            app.inspector.animar(fase)
            c=app.inspector.corte
            return [c.coords(i) for i in c.find_all()]
        self.assertNotEqual(fotograma(.2),fotograma(.7))
        app.deslizar(0)
        self.assertEqual(app.inspector.estado.pozos['8'].entrada,0)
        self.assertEqual(fotograma(.2),fotograma(.7))
        app.paso_manual()
        self.assertEqual(app.indice,1)
        app.reproducir()
        self.assertTrue(app.corriendo)
        app.reproducir()
        self.assertFalse(app.corriendo)
        app.pestanas.select(1)
        root.update()
        self.assertEqual(len(app.resultados.comparacion.get_children()),5)
        self.assertEqual(len(app.resultados.criticas.get_children()),59)
