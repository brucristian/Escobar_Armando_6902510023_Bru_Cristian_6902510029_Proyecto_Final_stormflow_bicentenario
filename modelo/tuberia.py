from dataclasses import dataclass


@dataclass(frozen=True)
class Tuberia:
    """Tramo dirigido con sus extremos, dimensiones y capacidad de transporte."""

    id: str
    origen: str
    destino: str
    longitud: float
    diametro: float
    rugosidad: float
    pendiente: float
    capacidad: float
