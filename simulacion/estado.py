from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EstadoPozo:
    entrada: float = 0
    salida: float = 0
    reserva: float = 0


@dataclass(frozen=True, slots=True)
class EstadoTubo:
    caudal: float = 0
    demanda_pct: float = 0
    uso_pct: float = 0
    en_transito: float = 0


@dataclass(frozen=True)
class Estado:
    segundos: int
    pozos: dict
    tubos: dict
    generado: float
    descargado: float
    reserva: float
    transito: float
    eventos: tuple

    @property
    def error_balance(self):
        return self.generado - self.descargado - self.reserva - self.transito
