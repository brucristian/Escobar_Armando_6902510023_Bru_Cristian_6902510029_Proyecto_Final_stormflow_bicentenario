import math
import tkinter as tk
from PIL import Image, ImageTk
from gui.tuberia_3d import EscenaTuberia
from tkinter import ttk

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs, camino


class Inspector(ttk.Frame):
    def __init__(self, padre, datos):
        super().__init__(padre, padding=(17, 8))
        self.datos = datos
        self.clave = None
        self.tipo = None
        self.estado = None
        self.titulo = ttk.Label(self, text='Selecciona una alcantarilla', font=('Arial',21,'bold'))
        self.titulo.pack(anchor='w')
        self.hora = ttk.Label(self)
        self.hora.pack(anchor='w', pady=(2,8))
        self.escena = EscenaTuberia()
        self.arrastre = None
        self.ventana_3d = None
        self.corte = tk.Canvas(self,width=340,height=185,bg='#123343',highlightthickness=0)
        self.corte.pack(fill='x')
        self.corte.bind('<ButtonPress-1>',lambda e:setattr(self,'arrastre',(e.x,e.y)))
        self.corte.bind('<B1-Motion>',self.girar)
        self.corte.bind('<ButtonRelease-1>',lambda e:setattr(self,'arrastre',None))
        self.etiqueta = ttk.Label(self, wraplength=265)
        self.etiqueta.pack(anchor='w',pady=5)
        self.ampliar = ttk.Button(self,text='Ampliar vista 3D',command=self.abrir_3d,style='Accion.TButton')
        self.metricas = ttk.Frame(self)
        self.metricas.pack(fill='x',pady=4)
        self.valores = []
        self.unidades = []
        for i,nombre in enumerate(('Entrada · L/s','Salida · L/s','Reserva · m³')):
            cuadro=tk.Frame(self.metricas,bg='#e1edec',padx=6,pady=5)
            cuadro.grid(row=0,column=i,sticky='nsew',padx=1)
            self.metricas.columnconfigure(i,weight=1)
            titulo=tk.Label(cuadro,text=nombre,bg='#e1edec',fg='#3e6165',font=('Arial',8))
            titulo.pack(anchor='w')
            self.unidades.append(titulo)
            v=tk.Label(cuadro,bg='#e1edec',fg='#12484d',font=('Arial',13,'bold'))
            v.pack(anchor='w')
            self.valores.append(v)
        self.cifras = ttk.Label(self, justify='left')
        self.cifras.pack(anchor='w',pady=3)
        ttk.Label(self,text='Eventos de este elemento',font=('Arial',10,'bold')).pack(anchor='w',pady=(8,3))
        self.eventos = tk.Listbox(self,height=5,width=34,relief='flat',bg='#f1f5f5',font=('Arial',9))
        self.eventos.pack(fill='x')
        self.recorrer = ttk.Button(self,text='Ver BFS, DFS y ruta a descarga',command=self.recorridos)
        self.recorrer.pack(anchor='w',pady=8)

    def cerrar_3d(self):
        if self.ventana_3d is not None:
            self.ventana_3d.destroy()
            self.ventana_3d = None

    def abrir_3d(self):
        if self.tipo != 'tubo':
            return
        if self.ventana_3d is not None:
            self.ventana_3d.lift()
            return
        self.ventana_3d = tk.Toplevel(self)
        self.ventana_3d.title('StormFlow · Inspección tridimensional')
        self.ventana_3d.geometry('740x460')
        self.ventana_3d.minsize(420,290)
        self.ventana_3d.protocol('WM_DELETE_WINDOW',self.cerrar_3d)
        self.ventana_3d.bind('<Escape>',lambda e:self.cerrar_3d())
        self.vista_grande = tk.Label(self.ventana_3d,bg='#e7f1f1',cursor='fleur')
        self.vista_grande.pack(fill='both',expand=True)
        self.descripcion_grande = ttk.Label(self.ventana_3d,padding=12)
        self.descripcion_grande.pack(fill='x')
        self.vista_grande.bind('<ButtonPress-1>',lambda e:setattr(self,'arrastre',(e.x,e.y)))
        self.vista_grande.bind('<B1-Motion>',self.girar)
        self.vista_grande.bind('<ButtonRelease-1>',lambda e:setattr(self,'arrastre',None))
    def girar(self,evento):
        if self.tipo=='tubo' and self.arrastre is not None:
            x,y=self.arrastre
            self.escena.girar(evento.x-x,evento.y-y)
            self.arrastre=(evento.x,evento.y)

    def indicadores(self,nombres,datos):
        self.metricas.pack(fill='x',pady=4,before=self.cifras)
        for titulo,valor,nombre,dato in zip(self.unidades,self.valores,nombres,datos):
            titulo.config(text=nombre)
            valor.config(text=f'{dato:.1f}')

    def recorridos(self):
        from tkinter import messagebox
        if self.tipo != 'pozo':
            return
        padres = dfs(self.datos.red, self.clave)
        destino = next((d for d in self.datos.descargas if d in padres), None)
        ruta = camino(padres, destino)
        messagebox.showinfo(f'Recorridos desde {self.clave}',
            'BFS · ' + ' → '.join(bfs(self.datos.red,self.clave)) +
            '\n\nDFS · ' + ' → '.join(padres) +
            '\n\nRuta DFS a descarga · ' + (' → '.join(ruta) or 'Sin ruta'))

    def mostrar(self, tipo, clave, estado, historial, consultas):
        self.tipo, self.clave, self.estado = tipo, clave, estado
        self.titulo.config(text=('Alcantarilla ' if tipo=='pozo' else 'Tubería ') + clave)
        self.hora.config(text=f'Instante simulado   {estado.segundos/60:g} min')
        sucesos = [(s,'Consulta por clic') for s,t,k in consultas if t==tipo and k==clave and s<=estado.segundos]
        if tipo == 'pozo':
            self.cerrar_3d()
            self.ampliar.pack_forget()
            pozo = self.datos.red.indice_pozos.obtener(clave)
            p = estado.pozos[clave]
            self.etiqueta.config(text='Corte ilustrativo · volumen en m³')
            self.indicadores(('Entrada · L/s','Salida · L/s','Reserva · m³'),(p.entrada*1000,p.salida*1000,p.reserva))
            self.cifras.config(text='Recibe por    ' + (', '.join(t.id for t in pozo.entradas) or 'Lluvia local')
                               + '\nSale por         ' + (', '.join(t.id for t in pozo.salidas) or 'Descarga final'))
            for e in historial:
                if e.segundos > estado.segundos:
                    break
                sucesos.extend((e.segundos,m) for k,m in e.eventos if k==clave)
            self.recorrer.state(['!disabled'])
        else:

            t = self.datos.red.indice_tubos.obtener(clave)
            s = estado.tubos[clave]
            self.ampliar.pack(anchor='w',before=self.cifras,pady=2)
            self.indicadores(('Caudal · L/s','Uso · %','En tránsito · m³'),(s.caudal*1000,s.uso_pct,s.en_transito))
            self.etiqueta.config(text='Arrastra la pieza para girarla · nivel ilustrativo')
            self.cifras.config(text=f'Pozo {t.origen}   →   Pozo {t.destino}     |     {t.longitud:g} m\n'
                              f'Diámetro {t.diametro:g} m   ·   Capacidad {t.capacidad*1000:.1f} L/s\n'
                              f'Pendiente {t.pendiente:g}   ·   Manning {t.rugosidad:g}   ·   Demanda {s.demanda_pct:.1f} %')
            self.recorrer.state(['disabled'])
        self.eventos.delete(0,'end')
        for minuto,mensaje in sorted(sucesos,key=lambda par:par[0],reverse=True):
            self.eventos.insert('end',f'{minuto/60:g} min · {mensaje}')
        self.animar(0)

    @staticmethod
    def ajustar(imagen,ancho,alto):
        factor = min(ancho/imagen.width,alto/imagen.height)
        return imagen.resize((max(1,round(imagen.width*factor)),max(1,round(imagen.height*factor))),Image.Resampling.BICUBIC)

    def animar(self, fase):
        c = self.corte
        c.delete('all')
        if self.estado is None:
            return
        w = max(272, c.winfo_width())
        if self.tipo == 'tubo':
            tubo = self.estado.tubos[self.clave]
            imagen = self.escena.imagen(w,185,fase,tubo.en_transito>1e-9,tubo.uso_pct)
            self.foto = ImageTk.PhotoImage(imagen)
            c.create_image(0,0,image=self.foto,anchor='nw')
            if self.ventana_3d is not None:
                ancho = max(100,self.vista_grande.winfo_width())
                alto = max(80,self.vista_grande.winfo_height())
                self.foto_grande = ImageTk.PhotoImage(imagen.resize((ancho,alto),Image.Resampling.BICUBIC)
                    if abs(ancho/alto-w/185)<.02 else self.ajustar(imagen,ancho,alto))
                self.vista_grande.config(image=self.foto_grande)
                self.descripcion_grande.config(text=f'{self.clave}    ·    {self.estado.segundos/60:g} min    ·    {tubo.caudal*1000:.1f} L/s    ·    Arrastra para girar')
            c.create_text(12,12,text='CORTE 3D',anchor='nw',fill='#205b67',font=('Arial',9,'bold'))
            return
        for x in range(0,w,20):
            c.create_line(x,0,x,180,fill='#193c4c')
        for y in range(0,180,20):
            c.create_line(0,y,w,y,fill='#193c4c')
        p = self.estado.pozos[self.clave]
        a,b = w*.27,w*.72
        c.create_polygon(a,32,b,32,b,149,a,149,fill='#193c4d',outline='#b2ced2',width=3)
        c.create_rectangle(5,41,a+2,55,fill='#d9e4e5',outline='#71868a')
        c.create_rectangle(b-2,133,w-5,146,fill='#d9e4e5',outline='#71868a')
        # Escala visual comprimida: la altura no representa metros de profundidad.
        nivel = 144 - (min(77, 12*math.log1p(p.reserva)) + (6 if p.entrada or p.salida else 0))
        if p.reserva>0 or p.entrada or p.salida:
            puntos = [(a+3,146)]
            for i in range(22):
                x = a+3 + (b-a-6)*i/21
                puntos.append((x,nivel + 2*math.sin(2*math.pi*(i/13+fase))))
            puntos.append((b-3,146))
            c.create_polygon(*[n for xy in puntos for n in xy],fill='#159dad',outline='')
            c.create_line(*[n for xy in puntos[1:-1] for n in xy],fill='#71fbe5',width=2,smooth=True)
            for i in range(8):
                x = a+8+(b-a-16)*((i*.137+fase*.13)%1)
                y = nivel+3+(143-nivel)*((i*.31-fase)%1)
                if y<144:
                    c.create_oval(x-1,y-1,x+1,y+1,outline='#89eee3')
        c.create_line(a-6,29,b+6,29,fill='#aac3c8',width=4)
        for i in range(7):
            x = a+(b-a)*i/7
            c.create_line(x,25,x+5,25,fill='#77959f',width=2)
        if p.entrada>0:
            c.create_line(8,49,a+10,49,a+18,nivel,fill='#279fc4',width=5)
            for i in range(3):
                x = 10 + (a-12)*((fase+i/3)%1)
                c.create_oval(x,47,x+4,50,fill='#d1f7ff',outline='')
        if p.salida>0:
            c.create_line(b-8,140,w-8,140,fill='#159dad',width=5)
            for i in range(3):
                x = b+(w-b-13)*((fase+i/3)%1)
                c.create_oval(x,138,x+4,141,fill='white',outline='')
        c.create_text(w/2,10,text='SECCIÓN DEL POZO',fill='#bedce0',font=('Arial',8,'bold'))
