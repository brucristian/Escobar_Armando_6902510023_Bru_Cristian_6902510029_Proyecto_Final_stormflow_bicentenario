import csv
import math
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk, ImageOps

from algoritmos.criticas import color

RECURSOS = Path(__file__).resolve().parents[1] / 'recursos'


class VisorMapa(tk.Canvas):
    """Plano local con zoom y arrastre. Coordenadas en píxeles del anexo."""
    def __init__(self, padre, datos, seleccionar):
        super().__init__(padre, highlightthickness=0, bg='#1c3544', width=560, height=430)
        self.datos, self.seleccionar = datos, seleccionar
        # El plano docente se digitaliza en dos tonos para que las conducciones destaquen.
        gris = Image.open(RECURSOS / 'plano.jpg').convert('L')
        self.base = ImageOps.colorize(gris,black='#6c8d9b',white='#1c3544')
        with (RECURSOS / 'ubicaciones.csv').open() as f:
            self.puntos = {r['id']: (int(r['x']), int(r['y'])) for r in csv.DictReader(f)}
        self.geografico = all(p.id in self.puntos for p in datos.red.pozos)
        if not self.geografico:
            # Red importada sin ubicaciones: se muestra explícitamente como esquema.
            try:
                import networkx as nx
            except ImportError:
                coordenadas = [(math.cos(2*math.pi*i/len(datos.red.pozos)),
                                math.sin(2*math.pi*i/len(datos.red.pozos)))
                               for i in range(len(datos.red.pozos))]
                posiciones = zip((p.id for p in datos.red.pozos), coordenadas)
            else:
                visual = nx.DiGraph()
                visual.add_edges_from((t.origen,t.destino) for t in datos.red.tuberias)
                posiciones = nx.spring_layout(visual,seed=14).items()
            for clave,(x,y) in posiciones:
                self.puntos[clave] = (330 + 240*x, 470 + 360*y)
        self.zoom = 2.4
        self.centro = [358, 438]
        self.seleccion = ('', '')
        self.estado = None
        self.fase = 0
        self.modo = 'demanda'
        self.clave_fondo = None
        self.bind('<Configure>', lambda e: self.dibujar())
        self.bind('<ButtonPress-1>', self.presionar)
        self.bind('<B1-Motion>', self.arrastrar)
        self.bind('<ButtonRelease-1>', self.soltar)
        self.bind('<MouseWheel>', lambda e: self.ampliar(1.2 if e.delta > 0 else 1/1.2, e.x, e.y))
        for boton, factor in [(4, 1.2), (5, 1/1.2)]:
            self.bind(f'<Button-{boton}>', lambda e, f=factor: self.ampliar(f, e.x, e.y))

    def escala(self):
        return self.zoom * min(self.winfo_width()/620, self.winfo_height()/990)

    def punto(self, clave):
        x, y = self.puntos[clave]
        s = self.escala()
        return ((x-self.centro[0])*s+self.winfo_width()/2,
                (y-self.centro[1])*s+self.winfo_height()/2)

    def ampliar(self, factor, x=None, y=None):
        anterior = self.escala()
        self.zoom = max(.75, min(7, self.zoom * factor))
        if x is not None:
            for i, distancia in enumerate((x-self.winfo_width()/2, y-self.winfo_height()/2)):
                self.centro[i] += distancia * (1/anterior - 1/self.escala())
        self.dibujar()

    def encuadrar(self):
        xs, ys = zip(*(self.puntos[p.id] for p in self.datos.red.pozos))
        self.centro = [(max(xs)+min(xs))/2,(max(ys)+min(ys))/2]
        base = self.escala()/self.zoom
        self.zoom = min((self.winfo_width()-75)/max(1,max(xs)-min(xs)),
                        (self.winfo_height()-90)/max(1,max(ys)-min(ys)))/base
        self.dibujar()

    def presionar(self, e):
        self.inicio = self.ultimo = (e.x, e.y)
        self.movido = False
        self.elegido = None
        # Las partículas y las líneas pueden pasar por encima de un marcador.
        candidatos = [(math.dist((e.x,e.y), self.punto(p.id)),p.id) for p in self.datos.red.pozos]
        distancia, clave = min(candidatos)
        if distancia <= 7:
            self.elegido = ('pozo', clave)
            return
        for item in reversed(self.find_overlapping(e.x-3, e.y-3, e.x+3, e.y+3)):
            for etiqueta in self.gettags(item):
                if etiqueta.startswith(('pozo:', 'tubo:')):
                    self.elegido = etiqueta.split(':', 1)
                    return

    def arrastrar(self, e):
        if math.dist(self.inicio, (e.x, e.y)) > 4:
            self.movido = True
        if self.movido:
            self.centro[0] -= (e.x-self.ultimo[0])/self.escala()
            self.centro[1] -= (e.y-self.ultimo[1])/self.escala()
            self.dibujar()
        self.ultimo = (e.x, e.y)

    def soltar(self, e):
        if not self.movido and self.elegido:
            self.seleccionar(*self.elegido)

    def dibujar(self):
        if self.estado is None or self.winfo_height() < 5:
            return
        self.delete('red')
        w, h, s = self.winfo_width(), self.winfo_height(), self.escala()
        clave = (w, h, s, *self.centro)
        if self.geografico and clave != self.clave_fondo:
            izquierda = self.centro[0] - w/(2*s)
            arriba = self.centro[1] - h/(2*s)
            img = self.base.transform((w,h), Image.Transform.AFFINE,
                    (1/s, 0, izquierda, 0, 1/s, arriba), Image.Resampling.BILINEAR, fillcolor='#1c3544')
            self.imagen = ImageTk.PhotoImage(img)
            self.delete('fondo')
            self.create_image(0,0,anchor='nw',image=self.imagen,tags='fondo')
            self.tag_lower('fondo')
            self.clave_fondo = clave
        for t in self.datos.red.tuberias:
            a, b = self.punto(t.origen), self.punto(t.destino)
            flujo = self.estado.tubos[t.id]
            pct = flujo.demanda_pct if self.modo == 'demanda' else flujo.uso_pct
            tono = color(pct) if flujo.caudal > 0 else '#7495a3'
            elegido = self.seleccion == ('tubo',t.id)
            tags = ('red', 'tubo:'+t.id)
            if self.seleccion[0]=='pozo' and self.seleccion[1] in (t.origen,t.destino):
                self.create_line(*a,*b,fill='#85b8bf',width=7,tags=tags)
            if elegido:
                self.create_line(*a,*b,fill='#93effa',width=8,tags=tags)
            self.create_line(*a,*b,fill=tono,width=4,arrow='last',arrowshape=(8,9,3),tags=tags)
        for p in self.datos.red.pozos:
            x,y = self.punto(p.id)
            activo = self.seleccion == ('pozo',p.id)
            radio = 7 if activo else 4
            tono = '#9b3355' if self.estado.pozos[p.id].reserva > 1e-8 else '#086472'
            if p.id in self.datos.descargas:
                tono = '#443b86'
            tags = ('red', 'pozo:'+p.id)
            if activo:
                self.create_oval(x-14,y-14,x+14,y+14,outline='#70fbe6',width=2,tags=tags)
            self.create_oval(x-radio,y-radio,x+radio,y+radio,fill=tono,outline='white',width=2,tags=tags)
            if self.zoom >= 1.4 or activo or p.id in self.datos.fuentes + self.datos.descargas:
                self.create_text(x+7,y-7,text=p.id,fill='#e8f9fa',anchor='sw',font=('Arial',9,'bold'),tags=tags)
        self.animar(self.fase)

    def animar(self, fase):
        self.fase = fase
        self.delete('particula')
        if self.estado is None:
            return
        for i,t in enumerate(self.datos.red.tuberias):
            if self.estado.tubos[t.id].en_transito < 1e-9:
                continue
            a,b = self.punto(t.origen), self.punto(t.destino)
            f = (fase + i*.19) % 1
            x,y = a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
            self.create_oval(x-2,y-2,x+2,y+2,fill='#adfff2',outline='',tags=('particula','tubo:'+t.id))
