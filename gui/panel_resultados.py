import tkinter as tk
from tkinter import ttk
from algoritmos.criticas import clasificar
from simulacion.motor import Motor


def tabla(padre, columnas, alto):
    vista = ttk.Treeview(padre,columns=[k for k,_,_ in columnas],show='headings',height=alto)
    for clave,nombre,ancho in columnas:
        vista.heading(clave,text=nombre)
        vista.column(clave,width=ancho,anchor='center')
    barra = ttk.Scrollbar(padre,orient='vertical',command=vista.yview)
    vista.configure(yscrollcommand=barra.set)
    barra.pack(side='right',fill='y')
    vista.pack(fill='both',expand=True)
    return vista


class Resultados(ttk.Frame):
    def __init__(self,padre, exportar):
        super().__init__(padre,padding=14)
        self.resumen = ttk.Label(self,font=('Arial',11,'bold'))
        self.resumen.pack(anchor='w',pady=5)
        ttk.Label(self,text='Comparación a igual duración, lluvia e intervalo').pack(anchor='w')
        marco = ttk.Frame(self)
        marco.pack(fill='x',pady=5)
        self.comparacion = tabla(marco,[('e','Escenario',130),('g','Generado (m³)',100),('r','En pozos (m³)',100),
                         ('tr','En tránsito (m³)',110),('d','Descarga (m³)',100),('c','Tubos con sobrecarga',135)],5)
        ttk.Label(self,text='Tuberías ordenadas por demanda máxima · escenario seleccionado',
                  font=('Arial',11,'bold')).pack(anchor='w',pady=(12,4))
        marco = ttk.Frame(self)
        marco.pack(fill='both',expand=True,pady=5)
        self.criticas = tabla(marco,[('t','Tubería',70),('p','Demanda máx. (%)',110),('m','Primer pico (min)',100),
                                     ('q','Caudal al pico (m³/s)',140),('u','Uso al pico (%)',105)],8)
        ttk.Button(self,text='Exportar detalle y eventos en CSV',command=exportar).pack(anchor='e',pady=5)

    def llenar(self,motor):
        self.comparacion.delete(*self.comparacion.get_children())
        self.criticas.delete(*self.criticas.get_children())
        final = motor.estados[-1]
        self.resumen.config(text=f'{motor.escenario.nombre}   ·   {final.segundos/60:g} min   ·   '
                            f'Error de balance {final.error_balance:.2e} m³')
        for escenario in motor.datos.escenarios:
            otro = motor
            if escenario != motor.escenario:
                otro = Motor(motor.datos,escenario,motor.paso,motor.lluvia)
                for _ in range(len(motor.estados)-1):
                    otro.avanzar()
            e = otro.estados[-1]
            picos = clasificar(otro.historial)
            cantidad = sum(v[0] > 100.0000001 for _,v in picos)
            self.comparacion.insert('','end',values=(escenario.nombre,*[f'{v:.2f}' for v in
                (e.generado,e.reserva,e.transito,e.descargado)],cantidad))
            if escenario == motor.escenario:
                for clave,(pct,seg,q) in picos:
                    t = motor.datos.red.indice_tubos.obtener(clave)
                    self.criticas.insert('','end',values=(clave,f'{pct:.1f}',f'{seg/60:g}',f'{q:.5f}',f'{100*q/t.capacidad:.1f}'))
