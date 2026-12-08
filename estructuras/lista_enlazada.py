"""Lista enlazada del curso. La referencia al último nodo agiliza el historial."""
from estructuras.cola import Nodo


class Lista:
    def __init__(self):
        self.primerNodo = self.ultimoNodo = None
        self.tamaño = 0

    def adicionar(self, nodo):
        nodo.sig = self.primerNodo
        self.primerNodo = nodo
        if self.ultimoNodo is None:
            self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def adicionarFinal(self, nodo):
        nodo.sig = None
        if self.ultimoNodo is None:
            self.primerNodo = nodo
        else:
            self.ultimoNodo.sig = nodo
        self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def __iter__(self):
        actual = self.primerNodo
        while actual is not None:
            yield actual.dato
            actual = actual.sig
