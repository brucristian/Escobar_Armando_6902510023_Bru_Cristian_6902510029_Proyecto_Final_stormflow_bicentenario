"""Malla de revolución y renderizado nativo con profundidad y perspectiva."""

from array import array
from functools import lru_cache
from math import sin, cos, tau
from pathlib import Path
import sys
from render3d.pozo import camara
from typing import Protocol, cast

import moderngl as gl
from PySide6.QtGui import QImage


@lru_cache(maxsize=2)
def malla(corte):
    """Genera la malla del tubo y los límites que separan los grupos de
    materiales para el dibujo."""
    datos = array("f")

    def rejilla(nx, ny, material, punto):
        """Convierte una cuadrícula de muestras en triángulos con posición,
        normal y material."""
        filas = [
            [(*punto(i / nx, j / ny), material) for j in range(ny + 1)]
            for i in range(nx + 1)
        ]
        for f, g in zip(filas, filas[1:]):
            for j in range(ny):
                datos.extend(f[j] + g[j] + g[j + 1] + f[j] + g[j + 1] + f[j + 1])

    def torno(perfil, mat, y=0.0, z=0.0, n=96, inicio=0.0, arco=tau):
        """Gira un perfil de radios sobre el eje del tubo para formar una
        superficie de revolución."""
        for (x, r), (xx, rr) in zip(perfil, perfil[1:]):

            def punto(u, v):
                """Interpola la posición y la normal entre dos anillos para una
                fracción del arco."""
                a = inicio + arco * v
                R = r + (rr - r) * u
                return (
                    x + (xx - x) * u,
                    y + R * cos(a),
                    z + R * sin(a),
                    r - rr,
                    (xx - x) * cos(a),
                    (xx - x) * sin(a),
                )

            rejilla(1, n, mat, punto)

    inicio, arco = (1.98, 3.98) if corte else (0, tau)
    if corte:
        for ang in (inicio, inicio + arco):
            rejilla(
                1,
                1,
                3,
                lambda u, v: (
                    -1.7 + 3.4 * u,
                    (0.93 + 0.12 * v) * cos(ang),
                    (0.93 + 0.12 * v) * sin(ang),
                    0,
                    -sin(ang),
                    cos(ang),
                ),
            )
    for lado in (-1, 1):

        def perfil(p, m):
            """Orienta el perfil hacia el extremo actual antes de generar su
            superficie."""
            torno([(lado * x, r) for x, r in p], m)

        perfil(
            [
                (1.65, 0.93),
                (1.65, 1.07),
                (1.69, 1.1),
                (1.89, 1.1),
                (2.04, 1.23),
                (2.04, 1.36),
                (2.09, 1.41),
                (2.37, 1.41),
                (2.41, 1.36),
                (2.41, 0.93),
            ],
            0,
        )
        perfil([(1.65, 0.93), (2.47, 0.93)], 4)
        perfil([(2.18, 1.415), (2.23, 1.415)], 2)
        perfil([(2.4, 1.35), (2.46, 1.34), (2.46, 0.96), (2.42, 0.93)], 1)
        perfil([(2.455, 1.01), (2.48, 1.01), (2.48, 0.93)], 3)
        # Cada brida lleva diez arandelas y pernos hexagonales.
        for j in range(10):
            a = j * tau / 10
            y, z = 1.18 * cos(a), 1.18 * sin(a)
            torno(
                [(2.46 * lado, 0.13), (2.49 * lado, 0.13), (2.49 * lado, 0.06)],
                2,
                y,
                z,
                24,
            )
            torno(
                [
                    (2.49 * lado, 0.108),
                    (2.58 * lado, 0.108),
                    (2.61 * lado, 0.087),
                    (2.61 * lado, 0),
                ],
                3,
                y,
                z,
                6,
                a,
            )
    metal = len(datos) // 7
    torno([(-1.7, 1.05), (1.7, 1.05)], 1, 0, 0, 128, inicio, arco)
    seco = len(datos) // 7
    rejilla(
        100,
        64,
        5,
        lambda u, v: (
            -2.44 + 4.88 * u,
            0.922 * cos(v * tau),
            0.922 * sin(v * tau),
            0,
            cos(v * tau),
            sin(v * tau),
        ),
    )
    rejilla(110, 32, 6, lambda u, v: (-2.44 + 4.88 * u, 0, 2 * v - 1, 0, 1, 0))
    for lado in (-1, 1):
        rejilla(
            1,
            96,
            5,
            lambda u, v: (
                2.44 * lado,
                0.922 * u * cos(v * tau),
                0.922 * u * sin(v * tau),
                lado,
                0,
                0,
            ),
        )
    return datos.tobytes(), metal, seco, len(datos) // 7


class CrearContexto(Protocol):
    def __call__(self, *, require: int, backend: str = ...) -> gl.Context:
        """Define la firma que debe aceptar la función que crea un contexto de
        OpenGL."""
        ...


class Motor3D:
    def __init__(self):
        """Prepara el contexto gráfico, compila los sombreadores y configura la
        mezcla y la profundidad."""
        # La opción backend de glcontext admite el nombre EGL en Linux.
        crear = cast(CrearContexto, gl.create_standalone_context)
        self.ctx = (
            crear(require=330, backend="egl")
            if sys.platform.startswith("linux")
            else crear(require=330)
        )
        base = Path(__file__).parent
        self.prog = self.ctx.program(
            vertex_shader=(base / "pieza.vert").read_text(),
            fragment_shader=(base / "pieza.frag").read_text(),
        )
        self.ctx.enable(gl.DEPTH_TEST | gl.BLEND)
        setattr(
            self.ctx,
            "blend_func",
            (
                gl.SRC_ALPHA,
                gl.ONE_MINUS_SRC_ALPHA,
                gl.ONE,
                gl.ONE_MINUS_SRC_ALPHA,
            ),
        )
        self.objetos = {}
        self.fbo = None

    def imagen(self, w, h, corte, giro, alto, zoom, uso, tiempo, pozo=None):
        """Renderiza el tubo o pozo con la cámara y el flujo indicados y devuelve
        la imagen que pinta Qt."""
        clave = (corte, pozo is not None)
        if clave not in self.objetos:
            data, m, s, n = malla(corte) if pozo is None else camara(corte)
            buf = self.ctx.buffer(data)
            self.objetos[clave] = (
                self.ctx.vertex_array(
                    self.prog, [(buf, "3f 3f 1f", "pos", "normal", "material")]
                ),
                m,
                s,
                n,
            )
        obj, m, s, n = self.objetos[clave]
        if self.fbo is None or self.fbo.size != (w, h):
            if self.fbo is not None:
                self.fbo.release()
            self.fbo = self.ctx.simple_framebuffer((w, h), components=4)
        f = self.fbo
        f.use()
        f.depth_mask = True
        f.clear(0, 0, 0, 0)
        for k, v in dict(
            giro=giro,
            alto=alto,
            zoom=zoom,
            aspecto=w / h,
            nivel=0.84 * (2 * uso - 1) if pozo is None else -1.29 + uso * 2.46,
            entrada=pozo[0] if pozo else 0.0,
            salida=pozo[1] if pozo else 0.0,
            tiempo=tiempo,
        ).items():
            uniforme = self.prog[k]
            assert isinstance(uniforme, gl.Uniform)
            uniforme.value = float(v)
        obj.render(vertices=m)
        if uso > 0:
            obj.render(vertices=n - s, first=s)
        f.depth_mask = False
        obj.render(vertices=s - m, first=m)
        f.depth_mask = True
        pixels = f.read(components=4)
        imagen = QImage(
            pixels, w, h, 4 * w, QImage.Format.Format_RGBA8888_Premultiplied
        )
        return (
            imagen.flipped()
            if hasattr(imagen, "flipped")
            else imagen.mirrored(False, True)
        )


@lru_cache(maxsize=1)
def motor():
    """Devuelve el motor gráfico compartido para reutilizar el contexto entre
    fotogramas."""
    return Motor3D()
