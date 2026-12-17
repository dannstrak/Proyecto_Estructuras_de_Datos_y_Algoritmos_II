"""Conectividad, componentes conexas y nodos aislados."""

from collections import deque
from dataclasses import dataclass

from modelos.grafo import Grafo

from .vista_no_dirigida import construir_vecindad


@dataclass
class ResultadoConectividad:
    es_conexo: bool
    componentes: list[list[str]]
    cantidad_componentes: int
    nodos_aislados: list[str]
    mensaje: str


class AnalizadorConectividad:
    def __init__(self, grafo: Grafo, ordenar_vecinos: bool = False):
        self.grafo = grafo
        self.ordenar_vecinos = ordenar_vecinos

    def componentes(self) -> list[list[str]]:
        """Componentes conexas (cada una en orden de descubrimiento BFS)."""
        vecindad = construir_vecindad(self.grafo, self.ordenar_vecinos)
        visitado: set[str] = set()
        resultado: list[list[str]] = []

        for raiz in vecindad:
            if raiz in visitado:
                continue

            visitado.add(raiz)
            cola = deque([raiz])
            componente = []

            while cola:
                u = cola.popleft()
                componente.append(u)
                for v in vecindad[u]:
                    if v not in visitado:
                        visitado.add(v)
                        cola.append(v)

            resultado.append(componente)

        return resultado

    def es_conexo(self) -> bool:
        """True si hay exactamente una componente.

        Convencion: el grafo vacio NO se considera conexo.
        """
        return len(self.componentes()) == 1

    def nodos_aislados(self) -> list[str]:
        """Nodos sin conexion activa con ningun otro nodo (bucles ignorados)."""
        vecindad = construir_vecindad(self.grafo, self.ordenar_vecinos)
        return [id_nodo for id_nodo, vecinos in vecindad.items()
                if not any(v != id_nodo for v in vecinos)]

    def analizar(self) -> ResultadoConectividad:
        componentes = self.componentes()
        aislados = self.nodos_aislados()
        conexo = len(componentes) == 1

        if not componentes:
            mensaje = "El grafo está vacío."
        elif conexo:
            mensaje = "El grafo es conexo."
        else:
            mensaje = (f"El grafo NO es conexo: tiene {len(componentes)} "
                       f"componentes.")

        return ResultadoConectividad(conexo, componentes, len(componentes),
                                     aislados, mensaje)



# --------------------------------------------------------------------------
# Función conectividad(grafo) -> (aislados, componentes)
# --------------------------------------------------------------------------
def conectividad(grafo: Grafo) -> tuple[list[str], list[list[str]]]:
    analizador = AnalizadorConectividad(grafo)
    return analizador.nodos_aislados(), analizador.componentes()
