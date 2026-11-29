from estructuras.cola import Nodo
from estructuras.lista_enlazada import Lista
from simulacion.estado import Estado, EstadoPozo, EstadoTubo
from simulacion.reglas import aporte_por_fuente, retraso


class Motor:
    """Transporta lotes de volumen (m³) entre fronteras de intervalos discretos."""
    def __init__(self, datos, escenario, paso=60, lluvia=600):
        if paso <= 0 or lluvia < 0:
            raise ValueError('Intervalo o duración de lluvia inválidos')
        self.datos, self.escenario = datos, escenario
        self.paso, self.lluvia = paso, lluvia
        self.aporte = aporte_por_fuente(datos.cuenca, escenario, len(datos.fuentes))
        self.retardos = {t.id: retraso(t, paso) for t in datos.red.tuberias}
        self.agenda = {}
        self.historial = Lista()
        inicio = Estado(0, {p.id: EstadoPozo() for p in datos.red.pozos},
                        {t.id: EstadoTubo() for t in datos.red.tuberias}, 0, 0, 0, 0, ())
        self.estados = [inicio]
        self.historial.adicionarFinal(Nodo(inicio))

    def avanzar(self):
        anterior = self.estados[-1]
        indice = len(self.estados) - 1
        paso = self.paso
        segundos_lluvia = min(paso, max(0, self.lluvia - anterior.segundos))
        volumen_fuente = self.aporte * segundos_lluvia
        entradas = {p.id: 0.0 for p in self.datos.red.pozos}
        transito = {k: v.en_transito for k, v in anterior.tubos.items()}
        eventos = []
        for clave in self.datos.fuentes:
            entradas[clave] += volumen_fuente
        for tubo, volumen in self.agenda.pop(indice, ()):
            entradas[tubo.destino] += volumen
            transito[tubo.id] -= volumen

        pozos, tubos = {}, {}
        descargado = anterior.descargado
        for pozo in self.datos.red.pozos:
            previo = anterior.pozos[pozo.id]
            disponible = entradas[pozo.id] + previo.reserva
            capacidad = sum(t.capacidad for t in pozo.salidas)
            if pozo.id in self.datos.descargas:
                enviado = disponible
                descargado += enviado
            else:
                enviado = min(disponible, capacidad * paso)
            for tubo in pozo.salidas:
                # En bifurcaciones, la cuota es proporcional a la capacidad suministrada.
                volumen = enviado * tubo.capacidad / capacidad
                if volumen > 0:
                    llegada = indice + self.retardos[tubo.id]
                    self.agenda.setdefault(llegada, []).append((tubo, volumen))
                transito[tubo.id] += volumen
                tubos[tubo.id] = EstadoTubo(volumen / paso, 100 * disponible / (capacidad * paso),
                                             100 * volumen / (paso * tubo.capacidad),
                                             max(0.0, transito[tubo.id]))
            actual = EstadoPozo(entradas[pozo.id] / paso, enviado / paso, disponible - enviado)
            pozos[pozo.id] = actual
            if actual.entrada > 1e-10 >= previo.entrada:
                eventos.append((pozo.id, 'Comenzó la entrada de agua'))
            if actual.entrada <= 1e-10 < previo.entrada:
                eventos.append((pozo.id, 'Cesó la entrada de agua'))
            if actual.reserva > 1e-8 >= previo.reserva:
                eventos.append((pozo.id, 'Comenzó la acumulación'))
            if actual.reserva <= 1e-8 < previo.reserva:
                eventos.append((pozo.id, 'Se evacuó el volumen acumulado'))

        estado = Estado(anterior.segundos + paso, pozos, tubos,
                        anterior.generado + volumen_fuente * len(self.datos.fuentes),
                        descargado, sum(p.reserva for p in pozos.values()),
                        sum(t.en_transito for t in tubos.values()), tuple(eventos))
        self.estados.append(estado)
        self.historial.adicionarFinal(Nodo(estado))
        return estado
