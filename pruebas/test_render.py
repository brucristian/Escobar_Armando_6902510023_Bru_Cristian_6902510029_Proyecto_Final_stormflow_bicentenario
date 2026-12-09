import unittest
from render3d.tubo import motor, malla


class PruebaTubo(unittest.TestCase):
    def test_geometria(self):
        """Verifica los límites de los grupos de vértices de la malla del tubo."""
        for corte in (True, False):
            data, metal, seco, total = malla(corte)
            self.assertTrue(0 < metal < seco < total)
            self.assertEqual(len(data), total * 7 * 4)

    def test_vistas(self):
        """Compara imágenes del tubo al cambiar el corte, el uso, la orientación
        y el tiempo."""
        renderer = motor()

        def imagen(uso, corte=True, angulo=0.6, t=0.0):
            """Renderiza un tubo con los parámetros de la prueba para comparar
            sus píxeles."""
            return renderer.imagen(420, 270, corte, angulo, 0.36, 0.92, uso, t)

        medio = imagen(0.5)
        for otra in (
            imagen(0.0),
            imagen(1.0),
            imagen(0.5, False),
            imagen(0.5, True, -0.8),
            imagen(0.5, t=1.0),
        ):
            self.assertFalse(otra.isNull())
            self.assertNotEqual(medio, otra)

    def test_pozo_con_y_sin_flujo(self):
        """Compara imágenes del pozo para verificar que el flujo y la reserva
        afectan el dibujo."""

        def ver(x, y, h, t=0.0):
            """Renderiza el pozo con entrada, salida, nivel y fase elegidos para
            la comparación."""
            return motor().imagen(420, 270, True, 0.48, 0.36, 0.92, h, t, (x, y))

        paso = ver(0.67, 0.67, 0.2)
        for otra in [
            ver(0, 0, 0),
            ver(0.67, 0, 0.65),
            ver(0, 0.67, 0.4),
            ver(0.67, 0.67, 0.2, 1.0),
            ver(0, 0, 0.7),
        ]:
            self.assertNotEqual(paso, otra)
