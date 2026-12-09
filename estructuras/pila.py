"""Adaptación de Stack del curso. pop devuelve el dato para usarlo en DFS."""


class Pila:
    def __init__(self):
        """Crea una pila vacía y pone su contador a cero."""
        self.primerNodo = None
        self.tamaño = 0

    def push(self, nodo):
        """Coloca el nuevo nodo en la cima y lo enlaza con la cima anterior."""
        nodo.sig = self.primerNodo
        self.primerNodo = nodo
        self.tamaño += 1
        return True

    def peek(self):
        """Consulta el dato de la cima sin retirarlo. Devuelve None cuando la
        pila está vacía."""
        return self.primerNodo.dato if self.primerNodo else None

    def pop(self):
        """Retira el dato de la cima y deja el nodo siguiente como nueva cima."""
        if self.primerNodo is None:
            return None
        dato = self.peek()
        self.primerNodo = self.primerNodo.sig
        self.tamaño -= 1
        return dato
