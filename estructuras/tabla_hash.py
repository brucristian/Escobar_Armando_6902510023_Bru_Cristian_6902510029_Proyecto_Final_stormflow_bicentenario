"""Tabla hash con encadenamiento para identificadores de infraestructura."""
class TablaHash:
    def __init__(self, capacidad=127):
        self.cubetas = [[] for _ in range(capacidad)]

    def _cubeta(self, clave):
        indice = 0
        for letra in clave:
            indice = (31 * indice + ord(letra)) % len(self.cubetas)
        return self.cubetas[indice]

    def obtener(self, clave):
        for identificador, valor in self._cubeta(clave):
            if clave == identificador:
                return valor
        return None

    def agregar(self, clave, valor):
        if self.obtener(clave) is not None:
            raise ValueError(f"Identificador repetido: {clave}")
        self._cubeta(clave).append((clave, valor))
