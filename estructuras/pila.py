"""Adaptación de Stack del curso. pop devuelve el dato para usarlo en DFS."""
class Pila:
    def __init__(self):
        self.primerNodo = None
        self.tamaño = 0

    def push(self, nodo):
        nodo.sig = self.primerNodo
        self.primerNodo = nodo
        self.tamaño += 1
        return True

    def peek(self):
        return self.primerNodo.dato if self.primerNodo else None

    def pop(self):
        if self.primerNodo is None:
            return None
        dato = self.peek()
        self.primerNodo = self.primerNodo.sig
        self.tamaño -= 1
        return dato
