from dataclasses import dataclass


@dataclass(frozen=True)
class Cuenca:
    """Guarda el coeficiente de escorrentía y el área de drenaje en hectáreas."""

    coeficiente: float
    hectareas: float
