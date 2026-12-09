"""Cámara de inspección, conexiones agregadas y agua móvil."""

from array import array
from math import cos, sin, tau
from functools import lru_cache


@lru_cache(maxsize=2)
def camara(corte):
    """Genera los vértices y límites de dibujo de la cámara del pozo, en corte o
    completa."""
    datos = array("f")

    def superficie(nx, ny, mat, fn):
        """Muestrea una superficie paramétrica y añade a la malla los triángulos
        con su material."""
        filas = [
            [(*fn(i / nx, j / ny), mat) for j in range(ny + 1)] for i in range(nx + 1)
        ]
        for f, g in zip(filas, filas[1:]):
            for j in range(ny):
                datos.extend(f[j] + g[j] + g[j + 1] + f[j] + g[j + 1] + f[j + 1])

    def perfil(puntos, mat, vertical=True, y0=0.0, x0=0.0, z0=0.0, abierto=False, n=80):
        """Gira segmentos del perfil alrededor del eje para formar paredes o
        conductos de la cámara."""
        for (x, r), (xx, rr) in zip(puntos, puntos[1:]):

            def punto(u, v):
                """Calcula la posición y la normal de una muestra entre dos
                radios del perfil del pozo."""
                a = (2.98 + 3.49 * v) if abierto else tau * v
                c, s = cos(a), sin(a)
                R = r + u * (rr - r)
                X = x + u * (xx - x)
                if vertical:
                    return x0 + R * c, X, z0 + R * s, (xx - x) * c, r - rr, (xx - x) * s
                return X, y0 + R * c, R * s, r - rr, (xx - x) * c, (xx - x) * s

            superficie(1, n, mat, punto)

    # Zócalo, aro superior, tapas y anclajes.
    perfil(
        [
            (-1.57, 0),
            (-1.57, 1.38),
            (-1.51, 1.45),
            (-1.34, 1.45),
            (-1.29, 1.37),
            (-1.29, 0),
        ],
        0,
    )
    perfil(
        [
            (1.25, 1.16),
            (1.25, 1.42),
            (1.3, 1.47),
            (1.47, 1.47),
            (1.52, 1.4),
            (1.52, 1.14),
            (1.25, 1.14),
        ],
        0,
    )
    perfil([(1.31, 1.475), (1.36, 1.475)], 2)
    perfil([(-1.48, 1.455), (-1.43, 1.455)], 2)
    for j in range(12):
        a = tau * j / 12
        perfil(
            [(1.52, 0.075), (1.58, 0.075), (1.6, 0.06), (1.6, 0)],
            3,
            True,
            0,
            1.29 * cos(a),
            1.29 * sin(a),
            False,
            6,
        )
    for lado, y in [(-1, 0.48), (1, -0.96)]:

        def boca(p, m):
            """Construye la boca de la conexión en el lado y la altura que
            corresponden."""
            perfil([(lado * x, r) for x, r in p], m, False, y)

        boca([(1.06, 0.31), (1.06, 0.39), (2.27, 0.39), (2.27, 0.31), (1.06, 0.31)], 4)
        for x in [1.32, 2.14]:
            boca(
                [
                    (x, 0.39),
                    (x, 0.49),
                    (x + 0.04, 0.53),
                    (x + 0.16, 0.53),
                    (x + 0.2, 0.49),
                    (x + 0.2, 0.31),
                ],
                0,
            )
            boca([(x + 0.08, 0.535), (x + 0.115, 0.535)], 2)
    if corte:
        perfil(
            [(-1.3, 1.32), (1.26, 1.32), (1.26, 1.18), (-1.3, 1.18)], 4, abierto=True
        )
        for a in (2.98, 6.47):
            superficie(
                1,
                1,
                3,
                lambda u, v: (
                    (1.18 + 0.14 * u) * cos(a),
                    -1.3 + 2.56 * v,
                    (1.18 + 0.14 * u) * sin(a),
                    -sin(a),
                    0,
                    cos(a),
                ),
            )
    metal = len(datos) // 7
    perfil([(-1.3, 1.33), (1.26, 1.33)], 1, abierto=corte)
    seco = len(datos) // 7
    # El shader ajusta la lámina y los chorros al instante seleccionado.
    superficie(
        1,
        100,
        8,
        lambda u, v: (
            1.17 * cos(tau * v),
            u,
            1.17 * sin(tau * v),
            cos(tau * v),
            0,
            sin(tau * v),
        ),
    )
    superficie(
        42,
        100,
        9,
        lambda u, v: (1.17 * u * cos(tau * v), 1, 1.17 * u * sin(tau * v), 0, 1, 0),
    )
    for lado, mat in [(-1, 10), (1, 11)]:
        superficie(
            30,
            40,
            mat,
            lambda u, v: (u, cos(tau * v), sin(tau * v), 0, cos(tau * v), sin(tau * v)),
        )
        superficie(
            1, 40, mat, lambda u, v: (1, u * cos(tau * v), u * sin(tau * v), lado, 0, 0)
        )
    return datos.tobytes(), metal, seco, len(datos) // 7
