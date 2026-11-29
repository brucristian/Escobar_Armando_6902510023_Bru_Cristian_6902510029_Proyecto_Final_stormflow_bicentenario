from estructuras.tabla_hash import TablaHash
from modelo.nodo import Pozo


class Grafo:
    """Cada pozo conserva listas de adyacencia de entrada y salida."""
    def __init__(self):
        self.pozos = []
        self.tuberias = []
        self.indice_pozos = TablaHash()
        self.indice_tubos = TablaHash()

    def _pozo(self, clave):
        pozo = self.indice_pozos.obtener(clave)
        if pozo is None:
            pozo = Pozo(clave)
            self.indice_pozos.agregar(clave, pozo)
            self.pozos.append(pozo)
        return pozo

    def conectar(self, tubo):
        self.indice_tubos.agregar(tubo.id, tubo)
        self._pozo(tubo.origen).salidas.append(tubo)
        self._pozo(tubo.destino).entradas.append(tubo)
        self.tuberias.append(tubo)
