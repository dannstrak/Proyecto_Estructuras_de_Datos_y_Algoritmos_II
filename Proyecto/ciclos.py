"""Deteccion de ciclos en un grafo no dirigido."""

from dataclasses import dataclass, field

from modelos.grafo import Grafo

from .vista_no_dirigida import construir_vecindad


@dataclass
class ResultadoCiclos:
    tiene_ciclo: bool
    ciclo: list[str] = field(default_factory=list)  # cerrado: [A, B, C, A]
    numero_ciclomatico: int = 0   # ciclos independientes = E - V + C
    cantidad_aristas: int = 0     # aristas no dirigidas distintas
    cantidad_componentes: int = 0


class DetectorCiclos:
    def __init__(self, grafo: Grafo, ordenar_vecinos: bool = False):
        self.grafo = grafo
        self.ordenar_vecinos = ordenar_vecinos

    def tiene_ciclo(self) -> bool:
        return self.detectar().tiene_ciclo

    def detectar(self) -> ResultadoCiclos:
        """DFS iterativo que recuerda el padre de cada nodo.

        Una arista a un nodo ya visitado que no es el padre ni un hijo es una
        arista de retroceso, es decir, un ciclo. Un bucle (A-A) tambien es ciclo.
        Devuelve el primer ciclo encontrado.
        """
        vecindad = construir_vecindad(self.grafo, self.ordenar_vecinos)

        visitado: set[str] = set()
        padres: dict[str, str | None] = {}
        ciclo: list[str] = []
        componentes = 0

        for raiz in vecindad:
            if raiz in visitado:
                continue

            componentes += 1
            visitado.add(raiz)
            padres[raiz] = None
            pendientes = [(raiz, iter(vecindad[raiz]))]

            while pendientes:
                u, vecinos = pendientes[-1]

                for v in vecinos:
                    if v == u:
                        if not ciclo:
                            ciclo = [u, u]
                    elif v == padres[u] or padres.get(v) == u:
                        continue  # arista del arbol, no es ciclo
                    elif v in visitado:
                        if not ciclo:
                            ciclo = self._reconstruir(u, v, padres)
                    else:
                        visitado.add(v)
                        padres[v] = u
                        pendientes.append((v, iter(vecindad[v])))
                        break
                else:
                    pendientes.pop()

        aristas = {frozenset((u, v)) for u in vecindad for v in vecindad[u]}
        cantidad_aristas = len(aristas)
        ciclomatico = cantidad_aristas - len(vecindad) + componentes

        return ResultadoCiclos(bool(ciclo), ciclo, ciclomatico,
                               cantidad_aristas, componentes)

    @staticmethod
    def _reconstruir(u: str, ancestro: str,
                     padres: dict[str, str | None]) -> list[str]:
        camino = [u]
        actual: str | None = u

        while actual is not None and actual != ancestro:
            actual = padres[actual]
            camino.append(actual)

        camino.reverse()           # ancestro ... u
        camino.append(ancestro)    # se cierra el ciclo
        return camino

