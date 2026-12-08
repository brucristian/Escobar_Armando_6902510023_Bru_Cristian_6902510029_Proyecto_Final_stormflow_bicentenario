"""Cola enlazada para los recorridos en amplitud de la red."""


class Nodo:
    def __init__(self, dato, sig=None):
        self.dato = dato
        self.sig = sig

    def getDato(self):
        return self.dato


class Cola:
    def __init__(self):
        self.primerNodo = None
        self.ultimoNodo = None
        self.tamaño = 0

    def estaVacia(self):
        return self.tamaño == 0

    def encolar(self, nodo):
        """Agrega un nodo nuevo al final de la cola."""
        if self.ultimoNodo is None:
            self.primerNodo = nodo
        else:
            self.ultimoNodo.sig = nodo
        self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def decolar(self):
        if self.primerNodo is None:
            print("La Cola esta vacia")
            return None

        dato = self.primerNodo.getDato()
        self.primerNodo = self.primerNodo.sig
        self.tamaño -= 1
        if self.estaVacia():
            self.ultimoNodo = None
        return dato
