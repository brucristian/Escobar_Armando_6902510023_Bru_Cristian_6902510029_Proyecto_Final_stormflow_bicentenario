"""Tabla hash con encadenamiento para identificadores de infraestructura."""


class TablaHash:
    def __init__(self, capacidad=127):
        """Reserva una lista de cubetas vacías para almacenar parejas de clave y
        valor."""
        self.cubetas = [[] for _ in range(capacidad)]

    def _cubeta(self, clave):
        """Calcula el índice a partir de los caracteres de la clave y devuelve su
        cubeta."""
        indice = 0
        for letra in clave:
            indice = (31 * indice + ord(letra)) % len(self.cubetas)
        return self.cubetas[indice]

    def obtener(self, clave):
        """Busca la clave dentro de su cubeta y devuelve el valor asociado o
        None."""
        for identificador, valor in self._cubeta(clave):
            if clave == identificador:
                return valor
        return None

    def agregar(self, clave, valor):
        """Rechaza identificadores repetidos y añade la nueva pareja a la cubeta
        correspondiente."""
        if self.obtener(clave) is not None:
            raise ValueError(f"Identificador repetido: {clave}")
        self._cubeta(clave).append((clave, valor))
