"""Cola enlazada para los recorridos en amplitud de la red."""


class Nodo:
    def __init__(self, dato, sig=None):
        """Guarda un dato y el enlace al nodo siguiente de la estructura."""
        self.dato = dato
        self.sig = sig

    def getDato(self):
        """Devuelve el dato almacenado en este nodo."""
        return self.dato


class Cola:
    def __init__(self):
        """Inicia una cola sin elementos, con referencias al primero y al último."""
        self.primerNodo = None
        self.ultimoNodo = None
        self.tamaño = 0

    def estaVacia(self):
        """Indica si el contador de elementos de la cola es cero."""
        return self.tamaño == 0

    def encolar(self, nodo):
        """Añade el nodo al final, actualiza el último enlace e incrementa el
        tamaño."""
        if self.ultimoNodo is None:
            self.primerNodo = nodo
        else:
            self.ultimoNodo.sig = nodo
        self.ultimoNodo = nodo
        self.tamaño += 1
        return True

    def decolar(self):
        """Retira y devuelve el dato más antiguo. Si la cola queda vacía, libera
        también la referencia al último nodo."""
        if self.primerNodo is None:
            print("La Cola esta vacia")
            return None

        dato = self.primerNodo.getDato()
        self.primerNodo = self.primerNodo.sig
        self.tamaño -= 1
        if self.estaVacia():
            self.ultimoNodo = None
        return dato
