from estructuras.cola import Nodo
from estructuras.pila import Pila


def dfs(red, inicio):
    """Explora las salidas con una pila y registra el padre con el que se
    descubre cada pozo."""
    pendientes = Pila()
    pendientes.push(Nodo((inicio, None)))
    padres = {}
    while pendientes.tamaño:
        par = pendientes.pop()
        if par is None:
            raise RuntimeError("Pila inconsistente")
        actual, padre = par
        if actual in padres:
            continue
        padres[actual] = padre
        for tubo in reversed(red.indice_pozos.obtener(actual).salidas):
            pendientes.push(Nodo((tubo.destino, actual)))
    return padres


def camino(padres, fin):
    """Reconstruye la ruta desde el origen hasta el destino siguiendo los padres
    de DFS. Devuelve una lista vacía si el destino es inalcanzable."""
    pila = Pila()
    if fin not in padres:
        return []
    while fin is not None:
        pila.push(Nodo(fin))
        fin = padres[fin]
    return [pila.pop() for _ in range(pila.tamaño)]
