"""Lista enlazada del curso. La referencia al último nodo agiliza el historial."""

from estructuras.cola import Nodo


class Lista:
    def __init__(self):
        """Prepara una lista vacía con referencias a sus dos extremos."""
        self.primerNodo = self.ultimoNodo = None
        self.tamaño = 0

    def adicionar(self, nodo):
        """Inserta el nodo al principio y actualiza el extremo final si era el
        primero."""
        nodo.sig = self.primerNodo
        self.primerNodo = nodo
        if self.ultimoNodo is None:
            self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def adicionarFinal(self, nodo):
        """Enlaza el nodo después del último para conservar el orden cronológico
        del historial."""
        nodo.sig = None
        if self.ultimoNodo is None:
            self.primerNodo = nodo
        else:
            self.ultimoNodo.sig = nodo
        self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def __iter__(self):
        """Entrega los datos uno por uno desde el primer enlace hasta el último."""
        actual = self.primerNodo
        while actual is not None:
            yield actual.dato
            actual = actual.sig
