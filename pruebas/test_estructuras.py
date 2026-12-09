import unittest
from estructuras.cola import Cola, Nodo
from estructuras.lista_enlazada import Lista
from estructuras.pila import Pila
from estructuras.tabla_hash import TablaHash


class Estructuras(unittest.TestCase):
    def test_cola_del_curso(self):
        """Comprueba que los datos salgan de la cola en el orden en que entraron."""
        cola = Cola()
        for x in [20, 20, 30]:
            cola.encolar(Nodo(x))
        self.assertEqual([cola.decolar() for _ in range(3)], [20, 20, 30])
        self.assertTrue(cola.estaVacia())
        self.assertIsNone(cola.ultimoNodo)

    def test_pila_y_lista(self):
        """Comprueba el orden de extracción de la pila y el recorrido de la lista
        enlazada."""
        pila, lista = Pila(), Lista()
        for x in (1, 2, 3):
            pila.push(Nodo(x))
            lista.adicionarFinal(Nodo(x))
        self.assertEqual([pila.pop() for _ in range(3)], [3, 2, 1])
        lista.adicionar(Nodo(0))
        self.assertEqual(list(lista), [0, 1, 2, 3])

    def test_colision(self):
        """Fuerza una colisión para comprobar que el índice distingue las claves
        de una misma cubeta."""
        tabla = TablaHash(1)
        tabla.agregar("8", 1)
        tabla.agregar("L", 2)
        self.assertEqual(tabla.obtener("8"), 1)
        self.assertEqual(tabla.obtener("L"), 2)
        with self.assertRaises(ValueError):
            tabla.agregar("L", 4)
