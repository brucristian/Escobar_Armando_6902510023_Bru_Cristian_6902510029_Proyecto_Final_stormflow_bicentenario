from dataclasses import dataclass


@dataclass(frozen=True)
class Tuberia:
    id: str
    origen: str
    destino: str
    longitud: float
    diametro: float
    rugosidad: float
    pendiente: float
    capacidad: float
