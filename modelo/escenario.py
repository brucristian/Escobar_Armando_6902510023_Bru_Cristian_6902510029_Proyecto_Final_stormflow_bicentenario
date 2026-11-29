from dataclasses import dataclass


@dataclass(frozen=True)
class Escenario:
    nombre: str
    intensidad: float
