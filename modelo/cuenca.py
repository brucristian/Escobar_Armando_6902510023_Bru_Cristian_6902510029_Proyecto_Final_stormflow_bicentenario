from dataclasses import dataclass


@dataclass(frozen=True)
class Cuenca:
    coeficiente: float
    hectareas: float
