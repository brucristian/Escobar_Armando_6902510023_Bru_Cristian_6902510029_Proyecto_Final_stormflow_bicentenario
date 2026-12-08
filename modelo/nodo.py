from dataclasses import dataclass, field


@dataclass
class Pozo:
    id: str
    salidas: list = field(default_factory=list)
    entradas: list = field(default_factory=list)
