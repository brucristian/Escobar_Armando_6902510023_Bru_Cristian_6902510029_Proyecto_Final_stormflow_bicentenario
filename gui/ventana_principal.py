import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from carga.lector_csv import cargar
from gui.visor_grafo import VisorMapa
from gui.detalle_pozo import Inspector
from gui.panel_resultados import Resultados
from algoritmos.criticas import COLORES
from simulacion.motor import Motor
from reportes.exportador_csv import exportar

RAIZ = Path(__file__).resolve().parents[1]


class Ventana:
    def __init__(self,root):
        self.root = root
        root.title('StormFlow · Ciudad Bicentenario')
        root.geometry('1180x790')
        root.minsize(880,650)
        self.datos = cargar(RAIZ/'datos')
        self.fase = 0
        self.corriendo = False
        self.marca = 0
        self.estilo()
        cab = tk.Frame(root,bg='#102a3b',padx=18,pady=10)
        cab.pack(fill='x')
        tk.Label(cab,text='StormFlow',font=('Arial',21,'bold'),fg='white',bg='#102a3b').pack(side='left')
        tk.Label(cab,text='Cartagena   /   Ciudad Bicentenario',font=('Arial',12),fg='#ccedeb',bg='#102a3b').pack(side='left',padx=15)
        self.pestanas = ttk.Notebook(root,style='Oculto.TNotebook')
        self.pestanas.pack(fill='both',expand=True)
        for titulo,accion in [('Abrir CSV',self.abrir),('Resultados',lambda:self.pestanas.select(1)),
                              ('Mapa',lambda:self.pestanas.select(0))]:
            tk.Button(cab,text=titulo,command=accion,bg='#203f50',fg='#f1faf9',relief='flat',
                      activebackground='#316074',activeforeground='white',borderwidth=0,
                      padx=13,pady=5,cursor='hand2').pack(side='right',padx=3)
        self.sim = ttk.Frame(self.pestanas,padding=(10,7))
        self.resultados = Resultados(self.pestanas,self.exportar)
        self.pestanas.add(self.sim,text='  Simulación  ')
        self.pestanas.add(self.resultados,text='  Resultados  ')
        self.controles()
        self.cuerpo = ttk.Frame(self.sim)
        self.pie()
        self.cuerpo.pack(fill='both',expand=True)
        self.crear_mapa()
        self.preparar(demo=True)
        self.pestanas.bind('<<NotebookTabChanged>>',self.cambiar_pestana)
        self.reloj()

    def estilo(self):
        estilo = ttk.Style(self.root)
        estilo.theme_use('clam')
        estilo.configure('.',font=('Arial',10))
        estilo.configure('TFrame',background='#f4f7f6')
        estilo.configure('TLabel',background='#f4f7f6',foreground='#1e3b43')
        estilo.configure('TButton',padding=(7,4))
        estilo.configure('Accion.TButton',foreground='white',background='#146974')
        estilo.map('Accion.TButton',background=[('active','#11545c')])

        estilo.layout('Oculto.TNotebook.Tab', [])
        estilo.configure('TNotebook',borderwidth=0,tabmargins=0)
        estilo.configure('TButton',background='#e5ecee',foreground='#143849',borderwidth=0,padding=(10,6))
        estilo.configure('Accion.TButton',background='#0f675e',foreground='white',borderwidth=0)
        estilo.configure('TScale',troughcolor='#d1dfe0',background='#119f94')
        estilo.configure('Treeview',rowheight=25,fieldbackground='white',background='white',borderwidth=0)
        estilo.configure('Treeview.Heading',background='#d7e6e5',foreground='#153846',borderwidth=0)

    def controles(self):
        fila = ttk.Frame(self.sim,padding=(6,3))
        fila.pack(fill='x')
        ttk.Label(fila,text='Red de drenaje',font=('Arial',21,'bold')).pack(side='left')
        ttk.Button(fila,text='Configurar lluvia',command=self.configurar).pack(side='right',padx=4)
        ttk.Button(fila,text='Buscar',command=self.buscar).pack(side='right')
        self.busqueda = ttk.Entry(fila,width=9)
        self.busqueda.pack(side='right',padx=4)
        self.busqueda.bind('<Return>',lambda e:self.buscar())
        ttk.Label(fila,text='Pozo o tubería').pack(side='right')
        resumen=tk.Frame(self.sim,bg='#dce8e8')
        resumen.pack(fill='x',pady=(3,7))
        self.lecturas=[]
        for columna,nombre in enumerate(('Escenario activo','Red cargada','Volumen en tránsito','Descarga acumulada')):
            tarjeta=tk.Frame(resumen,bg='#edf3f2',padx=11,pady=4)
            tarjeta.grid(row=0,column=columna,sticky='nsew',padx=1,pady=1)
            resumen.columnconfigure(columna,weight=1)
            tk.Label(tarjeta,text=nombre,fg='#46636a',bg='#edf3f2',font=('Arial',8)).pack(anchor='w')
            valor=tk.Label(tarjeta,bg='#edf3f2',fg='#173e4f',font=('Arial',11,'bold'))
            valor.pack(anchor='w')
            self.lecturas.append(valor)
        self.opciones = tk.Toplevel(self.root)
        self.opciones.withdraw()
        self.opciones.title('Configurar lluvia')
        self.opciones.transient(self.root)
        self.opciones.protocol('WM_DELETE_WINDOW',self.opciones.withdraw)
        panel = ttk.Frame(self.opciones,padding=20)
        panel.pack()
        ttk.Label(panel,text='Escenario de lluvia',font=('Arial',16,'bold')).grid(row=0,columnspan=2,pady=8)
        self.esc = ttk.Combobox(panel,width=21,state='readonly',values=[e.nombre for e in self.datos.escenarios])
        self.esc.current(min(2,len(self.datos.escenarios)-1))
        self.esc.grid(row=1,columnspan=2,sticky='ew',pady=5)
        self.variables = []
        for i,(nombre,inicial) in enumerate([('Lluvia (min)',10),('Duración total (min)',60),('Intervalo (s)',60)],2):
            ttk.Label(panel,text=nombre).grid(row=i,column=0,sticky='w',pady=5)
            var=tk.StringVar(value=str(inicial))
            self.variables.append(var)
            ttk.Entry(panel,textvariable=var,width=6).grid(row=i,column=1)
        ttk.Button(panel,text='Iniciar escenario',command=self.nueva,style='Accion.TButton').grid(row=5,columnspan=2,sticky='ew',pady=8)

    def configurar(self):
        self.opciones.deiconify()
        self.opciones.lift()

    def crear_mapa(self):
        for hijo in self.cuerpo.winfo_children():
            hijo.destroy()
        self.inspector = Inspector(self.cuerpo,self.datos)
        self.inspector.pack(side='right',fill='y')
        self.mapa = VisorMapa(self.cuerpo,self.datos,self.seleccionar)
        self.mapa.pack(side='left',expand=True,fill='both')
        botones = ttk.Frame(self.mapa)
        botones.place(x=9,y=9)
        for texto,factor in [('+',1.35),('-',1/1.35)]:
            ttk.Button(botones,text=texto,width=3,command=lambda f=factor:self.mapa.ampliar(f)).pack(side='left')
        ttk.Button(botones,text='Ver toda la red',command=self.mapa.encuadrar).pack(side='left')
        nombre = 'Plano M1-7B · posiciones aproximadas' if self.mapa.geografico else 'Red importada · esquema topológico'
        ttk.Label(self.mapa,text=nombre,padding=3).place(x=7,rely=1,y=-6,anchor='sw')

    def pie(self):
        fila = ttk.Frame(self.sim)
        fila.pack(side='bottom',fill='x',pady=4)
        self.escala_color = ttk.Combobox(fila,values=['Demanda / capacidad','Uso efectivo'],state='readonly',width=19)
        self.escala_color.current(0)
        self.escala_color.pack(side='left')
        self.escala_color.bind('<<ComboboxSelected>>',lambda e:self.refrescar())
        for nombre,tono in zip(('0–25 %','25–50 %','50–75 %','75–100 %','>100 %'),COLORES):
            tk.Label(fila,text='●',fg=tono,bg='#f4f7f6').pack(side='left',padx=(6,0))
            ttk.Label(fila,text=nombre).pack(side='left')
        self.boton = ttk.Button(fila,style='Accion.TButton',command=self.reproducir)
        self.boton.pack(side='right',padx=3)
        ttk.Button(fila,text='Paso +',command=self.paso_manual).pack(side='right')
        self.reloj_texto = ttk.Label(fila)
        self.reloj_texto.pack(side='right')
        self.tiempo = ttk.Scale(self.sim,from_=0,to=60,command=self.deslizar)
        self.tiempo.pack(side='bottom',fill='x',pady=(4,0))
        self.interno = False

    def preparar(self,demo=False):
        lluvia,duracion,paso = (int(v.get()) for v in self.variables)
        if not (0<=lluvia<=duracion<=1440 and duracion>0 and 1<=paso<=600):
            raise ValueError('Usa minutos enteros (0 ≤ lluvia ≤ duración ≤ 1440) y un paso de 1 a 600 s.')
        if duracion*60 % paso or duracion*60//paso > 1000:
            raise ValueError('El paso debe dividir la duración en un máximo de 1000 intervalos completos.')
        nuevo = Motor(self.datos,self.datos.escenarios[self.esc.current()],paso,lluvia*60)
        for _ in range(duracion*60//paso):
            nuevo.avanzar()
        self.motor = nuevo
        self.consultas = []
        self.indice = min(12,len(nuevo.estados)-1) if demo else 0
        self.corriendo = False
        self.resultados_pendientes = True
        self.tiempo.configure(to=len(nuevo.estados)-1)
        self.seleccion = ('tubo','P12') if demo and self.datos.red.indice_tubos.obtener('P12') else None
        self.inspector.cerrar_3d()
        self.inspector.ampliar.pack_forget()
        self.inspector.estado = None
        self.inspector.metricas.pack_forget()
        self.inspector.corte.delete('all')
        self.inspector.titulo.config(text='Selecciona una alcantarilla')
        self.inspector.etiqueta.config(text='Haz clic en el mapa para ver el movimiento del agua en ese instante.')
        self.inspector.hora.config(text='')
        self.inspector.cifras.config(text='')
        self.inspector.eventos.delete(0,'end')
        self.inspector.recorrer.state(['disabled'])
        self.refrescar()

    def nueva(self):
        try:
            self.preparar()
            self.opciones.withdraw()
            self.reproducir()
        except ValueError as error:
            messagebox.showerror('Configuración',str(error))

    def refrescar(self):
        estado = self.motor.estados[self.indice]
        self.interno = True
        self.tiempo.set(self.indice)
        self.interno = False
        self.mapa.estado = estado
        self.mapa.modo = 'demanda' if self.escala_color.current()==0 else 'uso'
        self.mapa.seleccion = self.seleccion or ('','')
        self.mapa.dibujar()
        if self.seleccion:
            self.inspector.mostrar(*self.seleccion,estado,self.motor.historial,self.consultas)
        self.boton.configure(text='Pausar' if self.corriendo else 'Reproducir')
        self.reloj_texto.config(text=f'{estado.segundos/60:g} / {self.motor.estados[-1].segundos/60:g} min')
        for lectura,texto in zip(self.lecturas,(
                f'{self.motor.escenario.nombre} · {self.motor.escenario.intensidad:g} mm/h',
                f'{len(self.datos.red.pozos)} pozos · {len(self.datos.red.tuberias)} tramos',
                f'{estado.transito:.2f} m³', f'{estado.descargado:.2f} m³')):
            lectura.config(text=texto)

    def seleccionar(self,tipo,clave):
        self.seleccion = (tipo,clave)
        self.consultas.append((self.motor.estados[self.indice].segundos,tipo,clave))
        self.refrescar()

    def buscar(self):
        clave = self.busqueda.get().strip().upper()
        for tipo,tabla in [('pozo',self.datos.red.indice_pozos),('tubo',self.datos.red.indice_tubos)]:
            elemento = tabla.obtener(clave)
            if elemento:
                punto = clave if tipo=='pozo' else elemento.origen
                self.mapa.centro = list(self.mapa.puntos[punto])
                self.mapa.zoom = max(1.5,self.mapa.zoom)
                self.seleccionar(tipo,clave)
                return
        messagebox.showinfo('Buscar','No se encontró ese identificador.')

    def reproducir(self):
        if self.indice==len(self.motor.estados)-1:
            self.indice = 0
        self.corriendo = not self.corriendo
        self.marca = 0
        self.refrescar()

    def paso_manual(self):
        self.corriendo = False
        self.indice = min(self.indice+1,len(self.motor.estados)-1)
        self.refrescar()

    def deslizar(self,valor):
        if self.interno:
            return
        self.corriendo = False
        self.indice = int(round(float(valor)))
        self.refrescar()

    def reloj(self):
        self.fase = (self.fase+.07)%1
        self.marca += 1
        if self.corriendo and self.marca>=14:
            self.marca = 0
            self.indice += 1
            if self.indice>=len(self.motor.estados)-1:
                self.indice = len(self.motor.estados)-1
                self.corriendo = False
            self.refrescar()
        # Las partículas ilustran el flujo del instante consultado incluso en pausa.
        self.mapa.animar(self.fase)
        self.inspector.animar(self.fase)
        self.root.after(70,self.reloj)

    def cambiar_pestana(self,event):
        if self.pestanas.index('current')==1:
            self.corriendo = False
            self.boton.config(text='Reproducir')
            if self.resultados_pendientes:
                self.resultados.llenar(self.motor)
                self.resultados_pendientes = False

    def exportar(self):
        ruta = filedialog.asksaveasfilename(defaultextension='.csv',initialfile='reporte_stormflow.csv')
        if ruta:
            try:
                exportar(ruta,self.motor,self.consultas)
            except OSError as error:
                messagebox.showerror('Reporte',str(error))
            else:
                messagebox.showinfo('Reporte','Se exportaron los intervalos, los caudales y los eventos.')

    def abrir(self):
        ruta = filedialog.askdirectory(title='Carpeta con los cinco archivos CSV')
        if not ruta:
            return
        try:
            nuevos = cargar(ruta)
        except (ValueError,OSError) as error:
            messagebox.showerror('Carga de datos',str(error))
            return
        self.datos = nuevos
        self.esc['values'] = [e.nombre for e in nuevos.escenarios]
        self.esc.current(0)
        for v,inicial in zip(self.variables,(10,60,60)):
            v.set(str(inicial))
        self.crear_mapa()
        self.preparar()
        self.pestanas.select(0)
