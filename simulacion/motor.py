from estructuras.cola import Nodo
from estructuras.lista_enlazada import Lista
from simulacion.estado import Estado, EstadoPozo, EstadoTubo
from simulacion.reglas import aporte_por_fuente, retraso


class Motor:
    """Transporta lotes de volumen (m³) entre fronteras de intervalos discretos."""

    def __init__(self, datos, escenario, paso=60, lluvia=600):
        """Valida el intervalo, calcula aportes y retardos e inicia el historial
        con la red vacía."""
        if paso <= 0 or lluvia < 0:
            raise ValueError("Intervalo o duración de lluvia inválidos")
        self.datos, self.escenario = datos, escenario
        self.paso, self.lluvia = paso, lluvia
        self.aporte = aporte_por_fuente(datos.cuenca, escenario, len(datos.fuentes))
        self.retardos = {t.id: retraso(t, paso) for t in datos.red.tuberias}
        self.agenda = {}
        self.historial = Lista()
        inicio = Estado(
            0,
            {p.id: EstadoPozo() for p in datos.red.pozos},
            {t.id: EstadoTubo() for t in datos.red.tuberias},
            0,
            0,
            0,
            0,
            (),
        )
        self.estados = [inicio]
        self.historial.adicionarFinal(Nodo(inicio))

    def avanzar(self):
        """Procesa la lluvia y las llegadas del intervalo, distribuye el volumen
        disponible y guarda el nuevo estado."""
        anterior = self.estados[-1]
        indice = len(self.estados) - 1
        paso = self.paso
        segundos_lluvia = min(paso, max(0, self.lluvia - anterior.segundos))
        volumen_fuente = self.aporte * segundos_lluvia
        entradas = {p.id: 0.0 for p in self.datos.red.pozos}
        transito = {k: v.en_transito for k, v in anterior.tubos.items()}
        eventos = []

        # El intervalo recibe agua de la lluvia y de los viajes que vencen ahora.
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
            # Primero se limita la salida total. La reserva espera al siguiente paso.
            self._despachar(
                pozo, disponible, enviado, capacidad, indice, transito, tubos
            )
            actual = EstadoPozo(
                entradas[pozo.id] / paso, enviado / paso, disponible - enviado
            )
            pozos[pozo.id] = actual
            eventos.extend(self._cambios(pozo.id, previo, actual))


        # Una instantánea reúne el balance de toda la red al terminar el intervalo.
        estado = Estado(
            anterior.segundos + paso,
            pozos,
            tubos,
            anterior.generado + volumen_fuente * len(self.datos.fuentes),
            descargado,
            sum(p.reserva for p in pozos.values()),
            sum(t.en_transito for t in tubos.values()),
            tuple(eventos),
        )
        self.estados.append(estado)
        self.historial.adicionarFinal(Nodo(estado))
        return estado

    def _despachar(self, pozo, disponible, enviado, capacidad, indice, transito, tubos):
        """Reparte el envío según la capacidad de cada salida, agenda las
        llegadas y registra demanda, uso y tránsito."""
        for tubo in pozo.salidas:
            proporcion = tubo.capacidad / capacidad
            volumen = enviado * proporcion
            if volumen > 0:
                llegada = indice + self.retardos[tubo.id]
                self.agenda.setdefault(llegada, []).append((tubo, volumen))
            transito[tubo.id] += volumen
            tubos[tubo.id] = EstadoTubo(
                caudal=volumen / self.paso,
                demanda_pct=100 * disponible / (capacidad * self.paso),
                uso_pct=100 * volumen / (self.paso * tubo.capacidad),
                en_transito=max(0.0, transito[tubo.id]),
            )

    @staticmethod
    def _cambios(clave, previo, actual):
        """Genera eventos cuando empieza o termina el ingreso de agua o la
        acumulación en un pozo."""
        if actual.entrada > 1e-10 >= previo.entrada:
            yield clave, "Comenzó la entrada de agua"
        if actual.entrada <= 1e-10 < previo.entrada:
            yield clave, "Cesó la entrada de agua"
        if actual.reserva > 1e-8 >= previo.reserva:
            yield clave, "Comenzó la acumulación"
        if actual.reserva <= 1e-8 < previo.reserva:
            yield clave, "Se evacuó el volumen acumulado"
