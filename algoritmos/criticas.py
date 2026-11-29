COLORES = ('#218451', '#e1b32d', '#ed811c', '#d4433d', '#831839')


def color(porcentaje):
    for limite, tono in zip((25, 50, 75, 100), COLORES):
        if porcentaje <= limite + 1e-9:
            return tono
    return COLORES[-1]


def clasificar(estados):
    """Máximo histórico de demanda, con minuto de la primera aparición."""
    picos = {}
    for estado in estados:
        for clave, tubo in estado.tubos.items():
            if clave not in picos or tubo.demanda_pct > picos[clave][0]:
                picos[clave] = (tubo.demanda_pct, estado.segundos, tubo.caudal)
    return sorted(picos.items(), key=lambda par: -par[1][0])
