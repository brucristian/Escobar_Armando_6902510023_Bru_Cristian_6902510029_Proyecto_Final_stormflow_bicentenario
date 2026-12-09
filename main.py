import sys, csv
# Escobar_Armando_6902510023_Bru_Cristian_6902510029_Proyecto_Final
try:
    from PySide6.QtWidgets import (
        QAbstractItemView,
        QApplication,
        QComboBox,
        QDialog,
        QFileDialog,
        QFormLayout,
        QFrame,
        QHBoxLayout,
        QHeaderView,
        QLabel,
        QLineEdit,
        QMessageBox,
        QPlainTextEdit,
        QProgressBar,
        QPushButton,
        QScrollArea,
        QScrollBar,
        QSlider,
        QSpinBox,
        QTableWidget,
        QTableWidgetItem,
        QVBoxLayout,
        QWidget,
    )
    from PySide6.QtCore import QPointF, QTimer, Qt
except ImportError as error:
    print("StormFlow no pudo cargar PySide6.", error)
    print("Intérprete seleccionado:", sys.executable)
    print("Si falta la dependencia, abre una terminal nueva en VS Code y ejecuta:")
    print("python -m pip install -r requirements.txt")
    sys.exit(1)
from carga.series import construir
from vistas import Mapa, Pieza, Curva, colores


def boton(txt, fn):
    """Crea un botón y conecta el clic con la función recibida."""
    b = QPushButton(txt)
    b.clicked.connect(lambda: fn())
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def label(txt="", size=13, color="#B9D9EF", bold=False):
    """Crea una etiqueta con el tamaño, color y grosor de letra indicados."""
    l = QLabel(txt)
    l.setStyleSheet(
        f"color:{color};font-size:{size}px;font-weight:{700 if bold else 400}"
    )
    return l


def fila(*items):
    """Coloca los controles en una fila e interpreta None como espacio flexible."""
    h = QHBoxLayout()
    for i in items:
        if i is None:
            h.addStretch()
        else:
            h.addWidget(i)
    return h


def panel(box, weight=0):
    """Añade un panel al contenedor y devuelve su distribución vertical para
    insertar controles."""
    f = QFrame()
    f.setObjectName("panel")
    box.addWidget(f, weight)
    v = QVBoxLayout(f)
    v.setContentsMargins(13, 12, 13, 12)
    v.setSpacing(9)
    return v


def tabla(headers, rows):
    """Construye una tabla de consulta con encabezados y selección por filas."""
    t = QTableWidget(len(rows), len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().hide()
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    for i, row in enumerate(rows):
        for j, x in enumerate(row):
            t.setItem(i, j, QTableWidgetItem(str(x)))
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return t


class StormFlow(QWidget):
    def __init__(self):
        """Calcula los escenarios iniciales, construye la ventana y conecta sus
        controles con el mapa y el reloj."""
        super().__init__()
        self.setWindowTitle("StormFlow  ·  Ciudad Bicentenario")
        self.resize(1360, 900)
        self.d = construir()
        self.t = self.d["tubos"]
        self.pts = {k: QPointF(*p) for k, p in self.d["puntos"].items()}
        self.sel = "P12"
        self.fase = 0
        self.onda = 0.0
        self.log = []
        self.links = {
            k: [i for i, t in self.t.items() if k in (t["origen"], t["destino"])]
            for k in self.pts
        }

        # Cabecera y acciones generales de la ventana.
        root = QVBoxLayout(self)
        root.setContentsMargins(13, 8, 13, 10)
        root.setSpacing(10)
        root.addLayout(
            fila(
                label(" ≈", 29, "#38BDF8", True),
                label("StormFlow   ", 21, "white", True),
                label("Red de alcantarillado    /    Ciudad Bicentenario"),
                None,
                boton("Resultados", self.resultados),
                boton("Configurar", self.config),
            )
        )
        sc = self.area_scroll = QScrollArea()
        sc.setWidgetResizable(True)
        root.addWidget(sc)
        body = QWidget()
        sc.setWidget(body)
        v = QVBoxLayout(body)
        v.setContentsMargins(0, 0, 3, 0)
        v.setSpacing(11)
        row = QHBoxLayout()
        row.setSpacing(12)
        v.addLayout(row, 1)

        # Panel izquierdo: lluvia, escala de colores y balance.
        side = panel(row)
        lateral = side.parentWidget()
        assert lateral is not None
        lateral.setFixedWidth(210)
        lateral.setStyleSheet("QFrame#panel{background:#0E1726}")
        self.intensidad = label("", 27, "#38BDF8", True)
        self.combo = QComboBox()
        self.combo.addItems(
            [f"{x['nombre']} · {x['intensidad']:g}" for x in self.d["escenarios"]]
        )
        self.combo.setCurrentIndex(2)
        self.medida = QComboBox()
        self.medida.addItems(["Uso efectivo", "Demanda"])
        self.balance = label()
        self.balance.setWordWrap(True)
        for w in [
            label("P R E C I P I T A C I Ó N", 11),
            self.intensidad,
            self.combo,
            label("388 ha ÷ 8 fuentes = 48,5 ha\npor entrada", 12),
            label("  "),
            label("U T I L I Z A C I Ó N", 11),
            self.medida,
        ]:
            side.addWidget(w)
        for c, txt in zip(
            colores,
            [
                "0–25 %  ·  Baja",
                ">25–50 %  ·  Moderada",
                ">50–75 %  ·  Alta",
                ">75–100 %  ·  Al límite",
                ">100 %  ·  Excedida",
            ],
        ):
            side.addLayout(fila(label("●", 14, c), label(txt, 12), None))
        side.addWidget(label("Plano M1-7B · posiciones\naproximadas", 12, "#94a3b8"))
        side.addSpacing(12)
        side.addWidget(label("B A L A N C E", 11))
        side.addWidget(self.balance)
        side.addStretch()

        # Panel central: búsqueda y navegación por el plano.
        mid = panel(row, 6)
        mid.setContentsMargins(5, 6, 5, 5)
        self.map = Mapa(self)
        self.busca = QLineEdit()
        self.busca.setPlaceholderText("Pozo o tramo")
        self.busca.returnPressed.connect(self.buscar)
        mid.addLayout(
            fila(
                self.busca,
                boton("Buscar", self.buscar),
                boton("Toda la red", self.todo),
                boton("−", lambda: self.map.zoom(1.25)),
                boton("+", lambda: self.map.zoom(0.8)),
            )
        )
        mid.addWidget(self.map, 1)

        # Panel derecho: pieza 3D, conexiones y curva de caudal.
        right = panel(row, 4)
        derecha = right.parentWidget()
        assert derecha is not None
        derecha.setMinimumWidth(364)
        self.title = label("", 18, "white", True)
        right.addLayout(fila(self.title, None, boton("Ampliar", self.ampliar)))
        self.pieza = Pieza(self)
        self.pieza.setMinimumHeight(214)
        self.tools = self.controles(self.pieza)
        right.addLayout(self.tools)
        right.addWidget(self.pieza, 1)
        right.addWidget(
            label("Arrastra para girar · Rueda para acercar · Nivel ilustrativo", 11)
        )
        self.cards = [label("", 16, "#38BDF8", True) for _ in range(3)]
        for l in self.cards:
            l.setStyleSheet(
                l.styleSheet()
                + ";background:#132238;border:1px solid #2A3B55;border-radius:7px;padding:7px"
            )
        right.addLayout(fila(*self.cards))
        self.ruta = QHBoxLayout()
        right.addLayout(self.ruta)
        self.con = QComboBox()
        self.con.activated.connect(
            lambda i: self.elegir(self.con.itemData(i)) if i else None
        )
        right.addLayout(fila(self.con, boton("Ficha técnica", self.ficha)))
        self.info = label("", 12)
        right.addWidget(self.info)
        self.bar = QProgressBar()
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        right.addWidget(self.bar)
        self.maximo = label("", 12, "white", True)
        right.addWidget(self.maximo)
        right.addWidget(Curva(self))

        # Controles de tiempo y reproducción.
        foot = panel(v)
        self.play = boton("Reproducir", self.toggle)
        self.play.setObjectName("play")
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.hora = label("", 13, "white", True)
        foot.addLayout(
            fila(self.play, boton("Paso +", self.paso), self.slider, self.hora)
        )
        self.base = panel(v)
        self.base.addLayout(
            fila(
                label("Sobrecargas del escenario", 17, "white", True),
                None,
                boton("Descargar CSV", self.exportar),
            )
        )
        self.base.addWidget(
            label(
                "Selecciona un tramo para ir al minuto de mayor demanda. Los tiempos están en minutos.",
                12,
            )
        )
        self.tab = None
        self.reloj = QTimer(self)
        self.reloj.timeout.connect(self.paso)
        self.anim = QTimer(self)
        self.anim.timeout.connect(self.mover)
        self.anim.start(55)
        self.cambiar(12)
        self.combo.currentIndexChanged.connect(
            lambda: self.cambiar(self.slider.value())
        )
        self.medida.currentIndexChanged.connect(self.pintar)
        self.slider.valueChanged.connect(self.pintar)

    def controles(self, p):
        """Crea los controles de corte, exterior y centrado para la pieza
        recibida."""

        def corte(b):
            """Cambia la modalidad de corte de la pieza y solicita que se dibuje
            otra vez."""
            p.corte = b
            p.update()

        return fila(
            boton("Corte", lambda: corte(True)),
            boton("Exterior", lambda: corte(False)),
            boton("Centrar", p.reset),
            None,
        )

    def mover(self):
        """Actualiza la fase de la animación y redibuja el mapa y la pieza sin
        avanzar el reloj simulado."""
        self.fase += 0.043
        if self.sel not in self.t:
            x, y, _ = self.e["pozos"][self.sel]
            self.onda += 0.09 * (max(x, y) * 1000 / max(self.pico, 1e-9)) ** 0.5
        self.map.update()
        self.pieza.update()

    def ampliar(self):
        """Abre una vista ampliada de la pieza con la orientación y el corte
        actuales."""
        d = QDialog(self)
        d.setWindowTitle(self.title.text())
        d.resize(950, 630)
        v = QVBoxLayout(d)
        p = Pieza(self)
        p.corte = self.pieza.corte
        p.giro, p.inclinacion, p.z = (
            self.pieza.giro,
            self.pieza.inclinacion,
            self.pieza.z,
        )
        v.addLayout(self.controles(p))
        v.addWidget(p, 1)
        self.anim.timeout.connect(p.update)
        d.exec()
        d.deleteLater()

    def buscar(self):
        """Busca el código escrito y selecciona el pozo o la tubería si existe."""
        k = self.busca.text().strip().upper()
        if k in self.t or k in self.pts:
            self.elegir(k)
        else:
            QMessageBox.information(
                self, "Buscar", "Identificador desconocido. Prueba con 9 o P12."
            )

    def todo(self):
        """Ajusta el centro y la escala del mapa para mostrar la red completa."""
        self.map.c = QPointF(386, 530)
        self.map.h = max(1100, 800 * self.map.height() / self.map.width())
        self.map.update()

    def elegir(self, k, centrar=True):
        """Registra la consulta, selecciona el elemento y actualiza su detalle.
        Puede centrar el mapa."""
        self.sel = k
        t = self.t.get(k)
        self.log.append([self.act["nombre"], self.e["tiempo"] / 60, k])
        if centrar:
            self.map.c = (
                (self.pts[t["origen"]] + self.pts[t["destino"]]) / 2
                if t
                else self.pts[k]
            )
            self.map.h = 465
        self.detalle()
        self.pintar()

    def detalle(self):
        """Reúne conexiones y series de caudal del elemento seleccionado y
        calcula sus máximos para la gráfica."""
        k = self.sel
        t = self.t.get(k)
        self.title.setText(("Tubería " if t else "Pozo ") + k)
        while self.ruta.count():
            item = self.ruta.takeAt(0)
            widget = item.widget() if item else None
            if widget is not None:
                widget.deleteLater()
        for j in range(3):
            item = self.tools.itemAt(j)
            widget = item.widget() if item else None
            if widget is not None:
                widget.setVisible(True)
        n = t["origen"] if t else k
        if t:
            for s in ["origen", "destino"]:
                x = t[s]
                self.ruta.addWidget(
                    boton(s.capitalize() + " · " + x, lambda x=x: self.elegir(x))
                )
                if s == "origen":
                    self.ruta.addWidget(label("  →  "))
        else:
            self.ruta.addWidget(
                label(
                    "Fuente"
                    if k in self.d["fuentes"]
                    else "Descarga" if k in self.d["fin"] else "Pozo de inspección"
                )
            )
        self.con.clear()
        self.con.addItem("Conexiones de " + n)
        for i in self.links[n]:
            self.con.addItem(
                i + "  ·  " + self.t[i]["origen"] + " → " + self.t[i]["destino"], i
            )
        self.hist = [
            e["tubos"][k][0] * 1000 if t else e["pozos"][k][0] * 1000
            for e in self.serie
        ]
        self.salida = [] if t else [e["pozos"][k][1] * 1000 for e in self.serie]
        self.pico = max(max(self.hist), max(self.salida, default=0.0))
        self.tope = 0.0 if t else max(e["pozos"][k][2] for e in self.serie)
        self.maximo.setText(
            ("Caudal · L/s" if t else "Entrada / Salida · L/s")
            + f'     Máx. {self.pico:,.2f}       0 – {self.d["duracion"]} min'
        )

    def pintar(self):
        """Lee la instantánea del reloj y actualiza indicadores, colores, balance
        y valores de la selección."""
        self.e = e = self.serie[self.slider.value()]
        k = self.sel
        t = self.t.get(k)
        j = self.medida.currentIndex() + 1
        self.val = {i: x[j] for i, x in e["tubos"].items()}
        self.val.update(
            {
                n: max((self.val[i] for i in ids), default=0)
                for n, ids in self.links.items()
            }
        )
        self.hora.setText(f" {e['tiempo']/60:g} / {self.d['duracion']} min ")
        self.balance.setText(
            f"Descarga {e['descargado']:,.2f} m³\nEn pozos {e['reserva']:,.2f} m³\nEn tránsito {e['transito']:,.2f} m³"
        )
        if t:
            q, u, dem, v = e["tubos"][k]
            items = [
                ("Caudal · L/s", q * 1000),
                ("Uso · %", u),
                ("Ø · mm", t["diametro"] * 1000),
            ]
            n = t["origen"]
        else:
            x, y, v = e["pozos"][k]
            items = [
                ("Entrada · L/s", x * 1000),
                ("Salida · L/s", y * 1000),
                ("Reserva · m³", v),
            ]
            n = k
        for l, (s, x) in zip(self.cards, items):
            l.setText(f"{s}\n{x:,.2f}")
        u = self.val[n]
        self.info.setText(f"Pozo {n}  ·  Máx. conectado     {u:,.1f} %")
        self.bar.setValue(min(100, round(u)))
        self.bar.setStyleSheet(
            "QProgressBar::chunk{background:"
            + colores[sum(u > i + 1e-7 for i in (25, 50, 75, 100))]
            + "}"
        )
        self.update()

    def cambiar(self, pos):
        """Carga la serie del escenario elegido, ajusta el reloj y reconstruye su
        tabla de sobrecargas."""
        self.parar()
        self.act = self.d["escenarios"][self.combo.currentIndex()]
        self.serie = self.act["serie"]
        self.intensidad.setText(f"{self.act['intensidad']:g} mm/h")
        self.slider.blockSignals(True)
        self.slider.setRange(0, len(self.serie) - 1)
        self.slider.setValue(pos)
        self.slider.blockSignals(False)
        self.detalle()
        self.pintar()
        if self.tab:
            self.base.removeWidget(self.tab)
            self.tab.deleteLater()
        self.rows = [
            [
                r["id"],
                r["inicio"] / 60,
                r["duracion"] / 60,
                r["pico"] / 60,
                r["demanda"],
                1000 * r["capacidad"],
                1000 * r["admitido"],
            ]
            for r in self.act["sobrecargas"]
        ]
        self.head = [
            "Tramo",
            "Inicio (min)",
            "Duración (min)",
            "Pico (min)",
            "Demanda %",
            "Capacidad L/s",
            "Admitido L/s",
        ]
        self.tab = tabla(
            self.head, [[r[0]] + [f"{x:,.2f}" for x in r[1:]] for r in self.rows]
        )
        self.tab.setFixedHeight(187 if self.rows else 60)
        self.tab.cellClicked.connect(self.saltar)
        self.base.addWidget(self.tab)

    def saltar(self, i, j):
        """Lleva el reloj al pico de la fila elegida y centra la vista en ese
        tramo."""
        self.parar()
        r = self.rows[i]
        self.slider.setValue(round(r[3] * 60 / self.d["paso"]))
        self.elegir(r[0])
        self.area_scroll.verticalScrollBar().setValue(0)

    def parar(self):
        """Detiene el reloj de reproducción y actualiza el texto del botón."""
        self.reloj.stop()
        self.play.setText("Reproducir")

    def toggle(self):
        """Alterna pausa y reproducción. Al reproducir desde el final vuelve al
        primer instante."""
        if self.reloj.isActive():
            self.parar()
        else:
            if self.slider.value() == self.slider.maximum():
                self.slider.setValue(0)
            self.reloj.start(550)
            self.play.setText("Pausar")

    def paso(self):
        """Avanza una muestra en la barra de tiempo y detiene el reloj al llegar
        al final."""
        self.slider.setValue(self.slider.value() + 1)
        if self.slider.value() == self.slider.maximum():
            self.parar()

    def ficha(self):
        """Muestra las propiedades del tramo o los recorridos y eventos
        acumulados del pozo seleccionado."""
        k = self.sel
        t = self.t.get(k)
        if t:
            q, u, d, v = self.e["tubos"][k]
            txt = f"Longitud   {t['longitud']} m\nDiámetro   {t['diametro']} m\nPendiente   {t['pendiente']}\nRugosidad   {t['rugosidad']}\nCapacidad   {t['capacidad']*1000:.3f} L/s\nDemanda   {d:.2f} %\nEn tránsito   {v:.3f} m³"
        else:
            txt = "\n\n".join(
                n.upper() + "   " + " → ".join(r) for n, r in self.d["rutas"][k].items()
            )
            txt += "\n\nEventos hasta este instante\n" + "\n".join(
                f"{e['tiempo']/60:g} min · {v[1]}"
                for e in self.serie[: self.slider.value() + 1]
                for v in e["eventos"]
                if v[0] == k
            )
        d = QDialog(self)
        d.setWindowTitle(self.title.text())
        v = QVBoxLayout(d)
        box = QPlainTextEdit(txt)
        box.setReadOnly(True)
        v.addWidget(box)
        d.resize(550, 340)
        d.exec()

    def resultados(self):
        """Compara el balance final de los escenarios y muestra los elementos
        consultados durante la sesión."""
        d = QDialog(self)
        d.setWindowTitle("Resultados")
        d.resize(920, 500)
        v = QVBoxLayout(d)
        v.addWidget(
            label("Balance final por escenario · volúmenes en m³", 18, "white", True)
        )
        rows = []
        for x in self.d["escenarios"]:
            e = x["serie"][-1]
            rows.append(
                [x["nombre"]]
                + [
                    f"{e[k]:,.2f}"
                    for k in ["generado", "reserva", "transito", "descargado"]
                ]
                + [len(x["sobrecargas"])]
            )
        v.addWidget(
            tabla(
                [
                    "Escenario",
                    "Generado",
                    "Pozos",
                    "Tránsito",
                    "Descarga",
                    "Sobrecargas",
                ],
                rows,
            )
        )
        v.addWidget(label("Consultas de esta sesión"))
        v.addWidget(tabla(["Escenario", "Minuto", "Elemento"], self.log))
        d.exec()

    def config(self):
        """Abre los controles de duración de lluvia, duración total y paso de la
        simulación."""
        self.parar()
        d = QDialog(self)
        d.setWindowTitle("Tiempo de simulación")
        v = QFormLayout(d)
        fields = []
        for k, s in zip(
            ["lluvia", "duracion", "paso"], ["Lluvia (min)", "Total (min)", "Paso (s)"]
        ):
            w = QSpinBox()
            w.setRange(0 if k == "lluvia" else 1, 600 if k == "paso" else 1440)
            w.setValue(self.d[k])
            fields.append(w)
            v.addRow(s, w)

        def calcular():
            """Recalcula las series con los tiempos elegidos y limpia las
            consultas tras una configuración válida."""
            try:
                self.d = construir(*(w.value() for w in fields))
            except ValueError as err:
                QMessageBox.warning(d, "Configuración", str(err))
                return
            self.log.clear()
            self.cambiar(0)
            d.accept()

        v.addRow(boton("Calcular los cinco escenarios", calcular))
        d.exec()

    def exportar(self):
        """Guarda en un CSV las filas de sobrecarga del escenario visible cuando
        se elige un destino."""
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar", "Sobrecargas.csv", "CSV (*.csv)"
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f, delimiter=";")
                    w.writerow(["Escenario"] + self.head)
                    for row in self.rows:
                        w.writerow([self.act["nombre"]] + row)
            except OSError as err:
                QMessageBox.warning(self, "Guardar", str(err))


def iniciar():
    """Configura la aplicación Qt y devuelve la instancia que ejecutará el ciclo
    de eventos."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
 QWidget{background:#0B1220;color:#E7EEF9;font:13px 'Segoe UI','Arial';}
 QFrame#panel{background:#111D2E;border:1px solid #2A3B55;border-radius:13px}
 QLabel,QSlider{background:transparent;border:none}
 QPushButton,QComboBox,QLineEdit,QSpinBox,QHeaderView::section{background:#132238;border:1px solid #2A3B55;border-radius:7px;padding:7px 10px}
 QPushButton:hover,QLineEdit:focus{color:#38BDF8;border-color:#38BDF8;background:#103451}
 QPushButton#play{background:#38BDF8;color:#0B1220;font-weight:bold;min-width:85px}
 QScrollArea,QTableWidget{border:none;gridline-color:#2A3B55;selection-background-color:#13597d}
 QSlider::groove:horizontal,QProgressBar{height:6px;background:#34465D;border-radius:3px}
 QSlider::sub-page:horizontal{background:#38BDF8;border-radius:3px}
 QSlider::handle:horizontal{background:#38BDF8;width:14px;margin:-4px 0;border-radius:7px}
 QScrollBar:vertical{width:10px;background:#0B1220}QScrollBar::handle:vertical{background:#354960;border-radius:4px;min-height:25px}
 """)
    return app


if __name__ == "__main__":
    app = iniciar()
    w = StormFlow()
    w.showMaximized()
    sys.exit(app.exec())
