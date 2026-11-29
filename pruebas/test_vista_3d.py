import unittest
from PIL import ImageChops
from gui.tuberia_3d import EscenaTuberia


class Vista3D(unittest.TestCase):
    def test_agua_tiempo_seco_y_rotacion(self):
        escena = EscenaTuberia()
        def imagen(fase,agua):
            return escena.imagen(240,140,fase,agua,65)
        inicial = imagen(0,True)
        self.assertIsNotNone(ImageChops.difference(inicial,imagen(.5,True)).getbbox())
        self.assertIsNone(ImageChops.difference(imagen(0,False),imagen(.5,False)).getbbox())
        escena.girar(80,40)
        self.assertIsNotNone(ImageChops.difference(inicial,imagen(0,True)).getbbox())
