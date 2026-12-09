from math import sin, cos, pi, hypot
from PySide6.QtCore import QPointF, QRectF, QSizeF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QImage,
    QPainter,
    QPainterPath,
    QPainterPathStroker,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PySide6.QtWidgets import QWidget
from carga.series import RAIZ

colores = ["#2DD4A7", "#FACC15", "#FB923C", "#FB5B5B", "#9F1239"]


def tono(v):
    """Devuelve el color de Qt que corresponde al porcentaje representado en el
    mapa."""
    return QColor(colores[sum(v > k + 1e-7 for k in (25, 50, 75, 100))])


class Mapa(QWidget):
    def __init__(self, a):
        """Carga y prepara el plano de fondo e inicializa el centro y la escala
        de la vista."""
        super().__init__()
        self.a = a
        self.c = QPointF(351, 423)
        self.h = 475.0
        self.plano = QPixmap(str(RAIZ / "recursos/plano.jpg"))
        img = self.plano.toImage().convertToFormat(QImage.Format.Format_Grayscale8)
        img.invertPixels()
        self.plano = QPixmap.fromImage(img)
        self.setMinimumSize(300, 340)

    def zoom(self, f):
        """Multiplica la altura visible por el factor y limita la escala antes de
        redibujar."""
        self.h = max(80, min(1700, self.h * f))
        self.update()

    def mousePressEvent(self, e):
        """Guarda la posición inicial para distinguir un clic de un arrastre del
        mapa."""
        self.inicio = self.ultimo = e.position()

    def mouseMoveEvent(self, e):
        """Desplaza el centro del mapa según la distancia arrastrada y la escala
        actual."""
        self.c -= (e.position() - self.ultimo) * self.h / self.height()
        self.ultimo = e.position()
        self.update()

    def mouseReleaseEvent(self, e):
        """Al detectar un clic corto, busca el elemento bajo el cursor y lo
        selecciona."""
        if (e.position() - self.inicio).manhattanLength() < 5:
            for k, path in reversed(self.zonas):
                if path.contains(e.position()):
                    self.a.elegir(k, False)
                    break

    def wheelEvent(self, e):
        """Acerca o aleja el mapa según el sentido de la rueda."""
        self.zoom(0.83 if e.angleDelta().y() > 0 else 1.2)

    def paintEvent(self, event):
        """Proyecta pozos y tuberías sobre el plano y registra sus zonas de
        selección."""
        a = self.a
        p = QPainter(self)
        p.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        s = self.height() / self.h
        o = QPointF(self.width() / 2, self.height() / 2) - self.c * s
        p.fillRect(self.rect(), QColor("#111D2E"))
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Screen)
        p.setOpacity(0.52)
        p.drawPixmap(
            QRectF(o, QSizeF(772 * s, 1061 * s)), self.plano, QRectF(self.plano.rect())
        )
        p.setOpacity(1)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        pts = {k: o + v * s for k, v in a.pts.items()}
        self.zonas = []
        stroke = QPainterPathStroker()
        stroke.setWidth(13)
        for k, t in a.t.items():
            x, y = pts[t["origen"]], pts[t["destino"]]
            d = y - x
            focus = a.sel in (k, t["origen"], t["destino"])
            path = QPainterPath(x)
            path.lineTo(y)
            self.zonas.append((k, stroke.createStroke(path)))
            for color, w in [
                (QColor("#38BDF8" if focus else "#354960"), 10 if focus else 7),
                (tono(a.val[k]), 4 if focus else 2),
            ]:
                p.setPen(QPen(color, w))
                p.drawLine(x, y)
            u = d / max(1, hypot(d.x(), d.y()))
            v = QPointF(-u.y(), u.x())
            m = x + d * (0.25 + 0.5 * (a.fase % 1) if a.e["tubos"][k][0] else 0.5)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#d9f6ff"))
            p.drawPolygon(QPolygonF([m + u * 4, m - u * 3 + v * 3, m - u * 3 - v * 3]))
        p.setFont(QFont("Arial", 8, QFont.Weight.Bold))
        for k, x in pts.items():
            r = 12 if k == a.sel else min(11, max(6, 9 * s))
            path = QPainterPath()
            path.addEllipse(x, r, r)
            self.zonas.append((k, path))
            p.setPen(QPen(QColor("white"), 2 if k == a.sel else 1))
            p.setBrush(tono(a.val[k]))
            p.drawPath(path)
            p.setPen(QColor("#061425" if a.val[k] <= 100 else "white"))
            p.drawText(
                QRectF(x.x() - 14, x.y() - 10, 28, 20), Qt.AlignmentFlag.AlignCenter, k
            )
        p.end()


class Pieza(QWidget):
    def __init__(self, a):
        """Prepara la vista de la pieza con corte inicial y cámara centrada."""
        super().__init__()
        self.a = a
        self.corte = True
        self.reset()
        self.setMinimumHeight(170)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def reset(self):
        """Restablece el giro, la inclinación y el acercamiento de la cámara."""
        self.giro = 0.60
        self.inclinacion = 0.36
        self.z = 0.92
        self.update()

    def mousePressEvent(self, e):
        """Guarda el punto de inicio del arrastre que rotará la pieza."""
        self.last = e.position()

    def mouseMoveEvent(self, e):
        """Convierte el desplazamiento del cursor en giro e inclinación de la
        cámara."""
        d = e.position() - self.last
        self.last = e.position()
        self.giro += d.x() * 0.012
        self.inclinacion = max(-1.3, min(1.3, self.inclinacion + d.y() * 0.01))
        self.update()

    def wheelEvent(self, e):
        """Ajusta el acercamiento de la pieza dentro del intervalo permitido."""
        self.z = min(3, max(0.45, self.z * (1.1 if e.angleDelta().y() > 0 else 0.91)))
        self.update()

    def paintEvent(self, event):
        """Dibuja la pieza con sus caudales actuales. Si falla el render 3D, usa
        la representación simplificada."""
        a = self.a
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QRadialGradient(QPointF(self.rect().center()), self.width() * 0.6)
        g.setColorAt(0, QColor("#223d57"))
        g.setColorAt(1, QColor("#091221"))
        p.fillRect(self.rect(), g)
        if not getattr(self, "fallo", False):
            try:
                from render3d.tubo import motor

                pozo = None
                if a.sel in a.t:
                    uso = min(1.0, a.e["tubos"][a.sel][1] / 100)
                else:
                    x, y, v = a.e["pozos"][a.sel]
                    pozo = (x * 1000 / max(a.pico, 1e-9), y * 1000 / max(a.pico, 1e-9))
                    flujo = max(pozo)
                    uso = (
                        0.055 + 0.18 * flujo**0.5 if flujo > 0 else 0.0
                    ) + 0.73 * v / max(a.tope, 1e-9)
                factor = min(2.0, 1800 / self.width(), 1200 / self.height())
                img = motor().imagen(
                    round(self.width() * factor),
                    round(self.height() * factor),
                    self.corte,
                    self.giro if pozo is None else self.giro - 0.12,
                    self.inclinacion,
                    self.z,
                    uso,
                    a.fase * 1.65 if pozo is None else a.onda,
                    pozo,
                )
                p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                p.drawImage(self.rect(), img)
                if pozo is not None:
                    p.setPen(QColor("#70defc"))
                    p.drawText(9, 18, f"Entrada  {pozo[0]*a.pico:.2f} L/s")
                    p.setPen(QColor("#45edba"))
                    p.drawText(
                        self.rect().adjusted(0, 0, -9, -6),
                        Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
                        f"Salida  {pozo[1]*a.pico:.2f} L/s",
                    )
                p.end()
                return
            except Exception as exc:
                self.fallo = True
                print("Vista simplificada. Falló OpenGL:", exc)
                self.setToolTip(str(exc))
        if a.sel in a.t:
            p.setPen(QColor("#ffce77"))
            p.drawText(8, 16, "Vista simplificada · revisa la terminal")
        p.translate(self.width() / 2, self.height() / 2)
        s = min(self.width() / 390, self.height() / 230) * self.z
        p.scale(s, s)
        if a.sel not in a.t:
            x, y, v = a.e["pozos"][a.sel]
            h = 95 * v / max(0.001, a.tope) + (25 if x or y else 0)
            p.setPen(QPen(QColor("#819bb7"), 6))
            p.drawRoundedRect(-85, -76, 170, 152, 12, 12)
            p.fillRect(QRectF(-81, 72 - h, 162, h), QColor("#078dc9"))
            for q, start, fin, dy in [(x, -178, -30, -40), (y, 30, 178, 60)]:
                if q:
                    p.setPen(
                        QPen(QColor("#38bdf8"), 5 + 12 * q * 1000 / max(0.001, a.pico))
                    )
                    p.drawLine(start, dy, fin, dy)
                    p.setPen(QPen(QColor("white"), 3))
                    for i in range(5):
                        xx = start + (i * 29 + a.onda * 60) % 144
                        p.drawLine(QPointF(xx, dy), QPointF(xx + 5, dy))
            p.setPen(Qt.GlobalColor.white)
            p.drawText(
                QRectF(-175, -20, 350, 40),
                Qt.AlignmentFlag.AlignCenter,
                f"{x*1000:.2f} → {y*1000:.2f} L/s",
            )
            p.end()
            return
        # Proyección ortográfica. Se ordenan las caras del cilindro por profundidad.
        p.rotate(self.inclinacion * 180 / pi)
        c, b = cos(self.giro), sin(self.giro)
        faces = []

        def ring(x, r, t):
            """Calcula las coordenadas 3D de un punto del anillo de la tubería para construir el
            dibujo simplificado."""
            return (x, r * sin(t), r * cos(t))

        def cara(points, color):
            """Reúne la cara proyectada con su profundidad y color para pintarla
            en orden."""
            faces.append(
                (
                    sum(x * b + z * c for x, y, z in points) / len(points),
                    QPolygonF([QPointF(x * c - z * b, y) for x, y, z in points]),
                    color,
                )
            )

        def banda(x, y, r, R, base, abierta=False):
            """Genera las caras de una banda entre dos anillos y deja visible el
            corte cuando corresponde."""
            for i in range(64):
                t = i * pi / 32
                u = t + pi / 32
                if abierta and cos(t + 0.05) * c > 0.32:
                    continue
                luz = (
                    0.48
                    + 0.55 * max(0, -sin(t) * 0.8 + cos(t) * c * 0.6)
                    + 0.28 * cos(t * 4) ** 10
                )
                color = QColor.fromRgbF(*[min(1, f * luz) for f in base])
                cara(
                    [ring(x, r, t), ring(y, R, t), ring(y, R, u), ring(x, r, u)], color
                )

        metal = (0.77, 0.86, 0.95)
        uso = a.e["tubos"][a.sel][1] / 100
        banda(-124, 124, 61, 61, metal, self.corte)
        banda(-124, 124, 54, 54, (0.36, 0.48, 0.61), self.corte)
        for sign in (-1, 1):
            for x, y, r, R in [
                (110, 114, 61, 74),
                (114, 131, 74, 74),
                (131, 131, 74, 54),
                (131, 110, 54, 54),
                (98, 104, 64, 64),
            ]:
                banda(sign * x, sign * y, r, R, metal)
        if uso > 0:
            r = 52 * min(1, uso) ** 0.5
            banda(-130, 130, r, r, (0.03, 0.85, 1))
            for j in range(8):
                x = (j * 32 + a.fase * 50) % 250 - 125
                banda(x, x + 2, r + 0.5, r + 0.5, (0.38, 1, 1))
            for sign in (-1, 1):
                banda(sign * 130, sign * 130, r, 0, (0.05, 0.75, 1))
        for _, poly, color in sorted(faces, key=lambda f: f[0]):
            p.setPen(QPen(color, 0.85))
            p.setBrush(color)
            p.drawPolygon(poly)
        p.end()


class Curva(QWidget):
    def __init__(self, a):
        """Vincula la gráfica con la ventana para consultar las series y el
        instante seleccionado."""
        super().__init__()
        self.a = a
        self.setFixedHeight(53)

    def mousePressEvent(self, e):
        """Traduce la posición horizontal del clic al índice del reloj de
        simulación."""
        self.a.slider.setValue(
            round(e.position().x() / self.width() * self.a.slider.maximum())
        )

    def paintEvent(self, event):
        """Traza la serie de caudal y el instante actual. Para los pozos
        superpone las curvas de entrada y salida."""
        a = self.a
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        m = max(a.pico, 0.00001)
        pts = [
            QPointF(i * w / (len(a.hist) - 1), 49 - 45 * v / m)
            for i, v in enumerate(a.hist)
        ]
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#173651"))
        p.drawPolygon(QPolygonF(pts + [QPointF(w, 50), QPointF(0, 50)]))
        p.setPen(QPen(QColor("#38BDF8"), 2))
        p.drawPolyline(QPolygonF(pts))
        if a.salida:
            p.setPen(QPen(QColor("#45edba"), 2, Qt.PenStyle.DashLine))
            p.drawPolyline(
                QPolygonF(
                    [
                        QPointF(i * w / (len(a.salida) - 1), 49 - 45 * v / m)
                        for i, v in enumerate(a.salida)
                    ]
                )
            )
        p.setPen(Qt.GlobalColor.white)
        x = pts[a.slider.value()].x()
        p.drawLine(QPointF(x, 0), QPointF(x, 51))
        p.end()
