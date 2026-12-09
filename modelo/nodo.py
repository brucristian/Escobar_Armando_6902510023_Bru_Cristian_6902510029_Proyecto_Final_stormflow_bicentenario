from dataclasses import dataclass, field


@dataclass
class Pozo:
    """Vértice de la red con identificador y listas de tramos entrantes y salientes."""

    id: str
    salidas: list = field(default_factory=list)
    entradas: list = field(default_factory=list)
