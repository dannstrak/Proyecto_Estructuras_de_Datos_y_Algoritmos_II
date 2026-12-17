class Arista:
    def __init__(self, origen: str, destino: str, costo: float,
                 capacidad: int, activa: bool = True):

        if origen.strip() and destino.strip():
            self.origen = origen.strip()
            self.destino = destino.strip()
        else:
            raise ValueError("Origen o destino vacíos, datos inválidos.")

        if type(costo) not in (int, float) or type(capacidad) is not int:
            raise TypeError("El costo debe ser numérico y la capacidad entera.")

        if costo >= 0 and capacidad >= 0:
            self.costo = costo
            self.capacidad = capacidad
        else:
            raise ValueError("El costo y la capacidad no pueden ser negativos.")

        if isinstance(activa, bool):
            self.activa = activa
        else:
            raise TypeError("El estado de la arista debe ser booleano.")

    def activar(self) -> None:
        self.activa = True

    def desactivar(self) -> None:
        self.activa = False

    def __str__(self) -> str:
        estado = "Activa" if self.activa else "Inactiva"
        return (f"{self.origen} -> {self.destino} | Costo: {self.costo} | "
                f"Capacidad: {self.capacidad} | {estado}")

