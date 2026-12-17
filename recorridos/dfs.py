"""Recorrido DFS con tiempos de descubrimiento/finalizacion y pila."""

from dataclasses import dataclass

from modelos.grafo import Grafo
from modelos.nodo import Nodo

from .vista_no_dirigida import construir_vecindad, validar_inicio

# Tabla 1: DFS
COLUMNAS_TABLA_DFS = (
    ("tiempo", "Tiempo"),
    ("descubre", "Descubre"),
    ("finaliza", "Finaliza"),
    ("padre", "Padre"),
    ("pila", "Pila"),
    ("vecinos", "Vecinos"),
)

# Tabla 2: DFS d/f
COLUMNAS_TABLA_DFS_DF = (
    ("vertice", "Vértice"),
    ("padre", "Padre"),
    ("descubrimiento", "Descubrimiento"),
    ("finaliza", "Finaliza"),
    ("descubre_finaliza", "Descubre/Finaliza"),
)


@dataclass
class ResultadoDFS:
    inicio: str
    orden_descubrimiento: list[str]
    orden_finalizacion: list[str]
    padres: dict[str, str | None]         # raices con padre None
    descubrimiento: dict[str, int]
    finalizacion: dict[str, int]
    tabla_dfs: list[dict]                 # Tabla 1
    tabla_df: list[dict]                  # Tabla 2
    aristas_arbol: list[tuple[str, str]]  # (padre, hijo), para resaltar
    no_alcanzados: list[str]


class DFS:
    def __init__(self, grafo: Grafo, ordenar_vecinos: bool = False):
        self.grafo = grafo
        self.ordenar_vecinos = ordenar_vecinos

    def ejecutar(self, inicio: str | Nodo | None = None,
                 recorrer_todo: bool = False) -> ResultadoDFS:
        """Ejecuta DFS (iterativo) desde 'inicio' (None = primer nodo).

        recorrer_todo=False: solo la componente del inicio; el resto queda
        en 'no_alcanzados'.
        recorrer_todo=True: continua con los nodos sin visitar (bosque DFS),
        tomandolos en el orden del grafo.

        Tabla 1: una fila por cada tick de tiempo (descubrir o finalizar):
          tiempo, descubre, finaliza, padre, pila (base -> tope), vecinos.
        Tabla 2: una fila por vertice visitado (en el orden del grafo):
          vertice, padre, descubrimiento, finaliza, descubre_finaliza.
        """
        inicio = validar_inicio(self.grafo, inicio)
        vecindad = construir_vecindad(self.grafo, self.ordenar_vecinos)

        tiempo = 0
        padres: dict[str, str | None] = {}
        descubrimiento: dict[str, int] = {}
        finalizacion: dict[str, int] = {}
        orden_desc: list[str] = []
        orden_fin: list[str] = []
        aristas_arbol: list[tuple[str, str]] = []
        pila: list[str] = []
        tabla_dfs: list[dict] = []

        def registrar(vertice: str, descubre: bool) -> None:
            tabla_dfs.append({
                "tiempo": tiempo,
                "descubre": vertice if descubre else None,
                "finaliza": None if descubre else vertice,
                "padre": padres[vertice],
                "pila": list(pila),
                "vecinos": list(vecindad[vertice]),
            })

        def descubrir(vertice: str, padre: str | None) -> None:
            nonlocal tiempo
            padres[vertice] = padre
            tiempo += 1
            descubrimiento[vertice] = tiempo
            orden_desc.append(vertice)
            pila.append(vertice)
            registrar(vertice, True)

        def explorar(raiz: str) -> None:
            nonlocal tiempo
            descubrir(raiz, None)
            pendientes = [(raiz, iter(vecindad[raiz]))]

            while pendientes:
                u, vecinos = pendientes[-1]

                for v in vecinos:
                    if v not in descubrimiento:
                        aristas_arbol.append((u, v))
                        descubrir(v, u)
                        pendientes.append((v, iter(vecindad[v])))
                        break
                else:
                    pendientes.pop()
                    pila.pop()
                    tiempo += 1
                    finalizacion[u] = tiempo
                    orden_fin.append(u)
                    registrar(u, False)

        explorar(inicio)

        if recorrer_todo:
            for id_nodo in self.grafo.nodos:
                if id_nodo not in descubrimiento:
                    explorar(id_nodo)

        tabla_df = []
        for id_nodo in self.grafo.nodos:
            if id_nodo in descubrimiento:
                d = descubrimiento[id_nodo]
                f = finalizacion[id_nodo]
                tabla_df.append({
                    "vertice": id_nodo,
                    "padre": padres[id_nodo],
                    "descubrimiento": d,
                    "finaliza": f,
                    "descubre_finaliza": f"{d}/{f}",
                })

        no_alcanzados = [n for n in self.grafo.nodos
                         if n not in descubrimiento]

        return ResultadoDFS(inicio, orden_desc, orden_fin, padres,
                            descubrimiento, finalizacion, tabla_dfs,
                            tabla_df, aristas_arbol, no_alcanzados)