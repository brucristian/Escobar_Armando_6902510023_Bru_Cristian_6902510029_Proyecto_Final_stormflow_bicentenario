from dataclasses import dataclass


@dataclass(frozen=True)
class Escenario:
    """Asocia el nombre de una condición de lluvia con su intensidad en mm/h."""

    nombre: str
    intensidad: float
