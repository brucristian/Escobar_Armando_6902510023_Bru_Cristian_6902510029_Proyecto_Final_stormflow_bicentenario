import unittest
from algoritmos.criticas import color, COLORES
from carga.lector_csv import cargar, Datos
from estructuras.grafo import Grafo
from modelo.cuenca import Cuenca
from modelo.escenario import Escenario
from modelo.tuberia import Tuberia
from pruebas.test_grafo import DATOS
from simulacion.motor import Motor
from simulacion.reglas import aporte_por_fuente


class Hidrologia(unittest.TestCase):
    def test_escenarios_balance_y_limites(self):
        """Verifica la conservación de volumen y el límite de uso en cada paso de
        los cinco escenarios."""
        d = cargar(DATOS)
        for e in d.escenarios:
            m = Motor(d, e, 60, 600)
            s = m.estados[-1]
            for _ in range(60):
                s = m.avanzar()
                self.assertLess(abs(s.error_balance), 1e-7)
                self.assertTrue(
                    all(0 <= t.uso_pct <= 100 + 1e-8 for t in s.tubos.values())
                )
            self.assertAlmostEqual(
                s.generado, 0.00278 * 0.75 * e.intensidad * 388 * 600
            )
            if e.intensidad == 0:
                self.assertEqual(s.transito + s.descargado + s.reserva, 0)
            else:
                self.assertGreater(s.descargado, 0)
                self.assertGreater(s.reserva, 0)

    def test_reparto_y_exceso(self):
        """Comprueba el reparto entre fuentes y salidas, la demanda excesiva y la
        reserva resultante."""
        d = cargar(DATOS)
        m = Motor(d, d.escenarios[-1], 60, 60)
        s = m.avanzar()
        self.assertAlmostEqual(sum(int(p.entrada > 0) for p in s.pozos.values()), 8)
        self.assertAlmostEqual(
            s.pozos["9"].entrada, aporte_por_fuente(d.cuenca, d.escenarios[-1], 8)
        )
        a, b = (d.red.indice_tubos.obtener(k) for k in ("P12", "P13"))
        assert a is not None and b is not None
        self.assertAlmostEqual(
            s.tubos[a.id].caudal / s.tubos[b.id].caudal, a.capacidad / b.capacidad
        )
        self.assertGreater(s.tubos[a.id].demanda_pct, 100)
        self.assertGreater(s.pozos["9"].reserva, 0)

    def test_transito_cese_y_repetibilidad(self):
        """Verifica el retraso de llegada y la repetibilidad con lluvia más corta
        que un intervalo."""
        red = Grafo()
        red.conectar(Tuberia("T", "a", "b", 100, 1, 0.015, 0.01, 1))
        d = Datos(red, ("a",), ("b",), Cuenca(0.5, 1), (Escenario("Ejemplo", 10),))

        def correr():
            """Ejecuta cuatro pasos desde una red inicial idéntica para comparar
            los estados obtenidos."""
            motor = Motor(d, d.escenarios[0], 60, 30)
            return [motor.avanzar() for _ in range(4)]

        estados = correr()
        self.assertEqual(estados, correr())
        self.assertEqual(estados[1].descargado, 0)
        self.assertAlmostEqual(estados[2].descargado, estados[0].generado)
        self.assertEqual(estados[-1].transito, 0)
        self.assertAlmostEqual(estados[0].generado, 0.00278 * 0.5 * 10 * 30)

    def test_umbrales(self):
        """Comprueba el color asignado a los límites de porcentaje y al exceso
        del 100 %."""
        self.assertEqual([color(x) for x in (25, 50, 75, 100, 101)], list(COLORES))
