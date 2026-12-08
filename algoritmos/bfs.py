from estructuras.cola import Cola, Nodo


def bfs(red, inicio):
    pendientes = Cola()
    pendientes.encolar(Nodo(inicio))
    visitados = {inicio}
    orden = []
    while not pendientes.estaVacia():
        actual = pendientes.decolar()
        orden.append(actual)
        for tubo in red.indice_pozos.obtener(actual).salidas:
            if tubo.destino not in visitados:
                visitados.add(tubo.destino)
                pendientes.encolar(Nodo(tubo.destino))
    return orden
