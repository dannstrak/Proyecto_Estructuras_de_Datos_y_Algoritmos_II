from enum import Enum

class TipoNodo (Enum):
    BODEGA = "bodega"
    CENTRO = "centro"
    PUNTO_ENTREGA = "punto_entrega"

class Nodo:
    def __init__(self, id_nodo: str, nombre: str, tipo: TipoNodo,  x : int | None = None, y : int | None = None):
        if id_nodo.strip() and nombre.strip():
            self.id_nodo = id_nodo.strip()
            self.nombre = nombre.strip()
        else:
            raise ValueError("Identificador o nombre no pueden estar vacios.")
        if isinstance(tipo, TipoNodo):
            self.tipo = tipo
        else:
            raise TypeError("No se puede registrar tipos no permitidos.")
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return f"{self.id_nodo} - {self.nombre} ({self.tipo.value})"


