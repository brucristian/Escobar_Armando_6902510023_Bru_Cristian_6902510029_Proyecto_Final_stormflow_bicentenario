"""Render ortográfico de un tubo seccionado. Eje X: sentido del transporte."""
import math
import numpy as np
from PIL import Image


class EscenaTuberia:
    def __init__(self):
        self.clave = None
        self.angulo = 28
        self.elevacion = 18

    def girar(self, dx, dy):
        self.angulo = np.clip(self.angulo + dx * .4, -66, 66)
        self.elevacion = np.clip(self.elevacion + dy * .3, 4, 45)

    def preparar(self, ancho, alto):
        clave = (ancho, alto, self.angulo, self.elevacion)
        if self.clave == clave:
            return
        self.clave = clave
        a, b = map(math.radians, (self.angulo, self.elevacion))
        vista = np.array([math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)])
        horizontal = np.array([math.cos(a), 0, -math.sin(a)])
        vertical = np.cross(vista, horizontal)
        self.vista = vista
        yy, xx = np.mgrid[:alto,:ancho]
        escala = min(ancho/6.05,alto/3.7)
        self.r = ((xx-ancho*.5)[...,None]*horizontal - (yy-alto*.51)[...,None]*vertical)/escala
        x,y,z = self.r.transpose(2,0,1)
        vx,vy,vz = vista
        self.fondo = np.empty((alto,ancho,3),dtype=float)
        sombra = .20*np.exp(-((xx-ancho*.53)/(ancho*.31))**2-((yy-alto*.82)/(alto*.062))**2)
        self.fondo[:] = np.array([231,241,241])*(1-sombra[...,None])
        self.profundidad = np.full((alto,ancho),-np.inf)
        self.agua_lateral = []
        self.agua_extremo = []
        luz = np.array([-.35,.81,.47])
        def pintar(t, mascara, color):
            visible = mascara & (t>self.profundidad)
            self.fondo[visible] = np.broadcast_to(color,self.fondo.shape)[visible]
            self.profundidad[visible] = t[visible]

        def cilindro(radio, xmin, xmax, material, recorte=False, agua=False):
            # Intersección de cada rayo de cámara con la superficie cilíndrica.
            aa = vy*vy+vz*vz
            bb = y*vy+z*vz
            disc = bb*bb-aa*(y*y+z*z-radio*radio)
            for signo in (-1,1):
                t = (-bb+signo*np.sqrt(np.maximum(0,disc)))/aa
                px,py,pz = x+vx*t,y+vy*t,z+vz*t
                mascara = (disc>=0)&(px>=xmin)&(px<=xmax)
                if agua:
                    self.agua_lateral.append((t,mascara,px,py,pz))
                    continue
                if recorte:
                    mascara &= (pz < -.45) | (py < -.78)
                ndl = (py*luz[1]+pz*luz[2])/radio
                brillo = .52+.35*np.abs(ndl)+.19*np.maximum(0,ndl)**8
                pintar(t,mascara,brillo[...,None]*material)
        def cara(px,interior,exterior,material,agua=False):
            if abs(vx)<.0001:
                return
            t=(px-x)/vx
            py,pz=y+vy*t,z+vz*t
            rr=py*py+pz*pz
            mascara=(rr<=exterior**2)&(rr>=interior**2)
            if agua:
                self.agua_extremo.append((t,mascara,px,py,pz))
            else:
                pintar(t,mascara,material)

        metal=np.array([129,161,171])
        cilindro(1,-2.15,2.15,metal,True)
        cilindro(.93,-2.15,2.15,np.array([171,189,192]),True)
        for lado in (-1,1):
            ini,fin=sorted([lado*2.15,lado*1.97])
            cilindro(1.07,ini,fin,np.array([104,139,148]))
            cilindro(.94,ini,fin,np.array([110,132,139]))
            for extremo in (ini,fin):
                cara(extremo,.94,1.07,np.array([157,181,186]))
            cara(lado*2.1,0,.915,None,True)
        cilindro(.915,-2.10,2.10,None,agua=True)

    def imagen(self, ancho, alto, fase, con_agua, uso):
        self.preparar(ancho,alto)
        rgb=self.fondo.copy()
        if con_agua:
            depth=self.profundidad.copy()
            # Nivel esquemático. El modelo de la red no calcula tirante hidráulico.
            nivel=-.46+.69*min(1,max(0,uso)/100)
            onda=2*math.pi*fase
            for t,mask,x,y,z in self.agua_lateral+self.agua_extremo:
                sup=nivel+.044*np.sin(5*x-onda+z*1.4)
                visible=mask & (t>depth) & (y<=sup)
                matiz=np.clip(.50+.48*y+.13*z,0,1)
                color=np.array([4,89,129])+matiz[...,None]*np.array([5,100,84])
                rgb[visible]=color[visible]
                depth[visible]=t[visible]
            x,y,z=self.r.transpose(2,0,1)
            vx,vy,vz=self.vista
            t=(nivel-y)/vy
            for _ in range(3):
                px,pz=x+vx*t,z+vz*t
                t=(nivel+.044*np.sin(5*px-onda+pz*1.4)-y)/vy
            px,py,pz=x+vx*t,y+vy*t,z+vz*t
            visible=(np.abs(px)<2.1)&(py*py+pz*pz<=.915**2)&(t>depth)
            cresta=(.5+.5*np.cos(5*px-onda+pz*1.4))**5
            reflejo=(.5+.5*np.sin(11*px-2*onda+pz*4+np.sin(7*pz)))**18
            brillo=.24+.42*cresta+.34*reflejo
            rgb[visible]=(np.array([10,159,180])+brillo[...,None]*[110,84,59])[visible]
        return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
