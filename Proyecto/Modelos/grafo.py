from .nodo import Nodo
from .arista import Arista


class Grafo:
    def __init__(self):
        self.nodos: dict[str, Nodo] = {}
        self.adyacencia: dict[str, list[Arista]] = {}
        self.indices: dict[str, int] = {}
        self.matriz: list[list[Arista | None]] | None = None

    def agregar_nodo(self, nodo: Nodo) -> None:
        if not isinstance(nodo, Nodo):
            raise TypeError("Se esperaba un objeto Nodo.")

        if nodo.id_nodo in self.nodos:
            raise ValueError("El nodo ya existe en el grafo.")

        self.indices[nodo.id_nodo] = len(self.nodos)
        self.nodos[nodo.id_nodo] = nodo
        self.adyacencia[nodo.id_nodo] = []
        self.matriz = None

    def agregar_arista(self, arista: Arista) -> None:
        if not isinstance(arista, Arista):
            raise TypeError("Se esperaba un objeto Arista.")

        if arista.origen not in self.nodos or arista.destino not in self.nodos:
            raise ValueError("El nodo origen o destino no existe.")

        if self.buscar_arista_lista(arista.origen, arista.destino) is not None:
            raise ValueError("La arista ya existe.")

        self.adyacencia[arista.origen].append(arista)
        self.matriz = None

    def obtener_nodo(self, id_nodo: str) -> Nodo | None:
        return self.nodos.get(id_nodo)

    def obtener_nodos(self) -> list[Nodo]:
        return list(self.nodos.values())

    def obtener_vecinos(self, id_nodo: str) -> list[str]:
        if id_nodo not in self.nodos:
            raise ValueError("El nodo no existe.")

        vecinos = []

        for arista in self.adyacencia[id_nodo]:
            if arista.activa:
                vecinos.append(arista.destino)

        return vecinos

    def obtener_aristas_salientes(self, id_nodo: str) -> list[Arista]:
        if id_nodo not in self.nodos:
            raise ValueError("El nodo no existe.")

        return self.adyacencia[id_nodo].copy()

    def obtener_aristas(self) -> list[Arista]:
        aristas = []

        for lista in self.adyacencia.values():
            aristas.extend(lista)

        return aristas

    def cantidad_nodos(self) -> int:
        return len(self.nodos)

    def cantidad_aristas(self) -> int:
        cantidad = 0

        for lista in self.adyacencia.values():
            cantidad += len(lista)

        return cantidad

    def buscar_arista_lista(self, origen: str,
                            destino: str) -> Arista | None:

        if origen not in self.nodos or destino not in self.nodos:
            raise ValueError("El nodo origen o destino no existe.")

        for arista in self.adyacencia[origen]:
            if arista.destino == destino:
                return arista

        return None

    def construir_matriz(self) -> list[list[Arista | None]]:
        n = self.cantidad_nodos()

        self.matriz = [[None for _ in range(n)] for _ in range(n)]

        for origen in self.adyacencia:
            for arista in self.adyacencia[origen]:
                fila = self.indices[arista.origen]
                columna = self.indices[arista.destino]

                self.matriz[fila][columna] = arista

        return self.matriz

    def buscar_arista_matriz(self, origen: str,
                             destino: str) -> Arista | None:

        if origen not in self.nodos or destino not in self.nodos:
            raise ValueError("El nodo origen o destino no existe.")

        if self.matriz is None:
            self.construir_matriz()

        fila = self.indices[origen]
        columna = self.indices[destino]

        return self.matriz[fila][columna]

    def cambiar_estado_arista(self, origen: str,
                              destino: str, activa: bool) -> None:

        if not isinstance(activa, bool):
            raise TypeError("El estado debe ser booleano.")

        arista = self.buscar_arista_lista(origen, destino)

        if arista is None:
            raise ValueError("La arista no existe.")

        if activa:
            arista.activar()
        else:
            arista.desactivar()

    def __str__(self) -> str:
        resultado = ""

        for id_nodo in self.adyacencia:
            vecinos = self.obtener_vecinos(id_nodo)
            resultado += f"{id_nodo} -> {vecinos}\n"

        return resultado

