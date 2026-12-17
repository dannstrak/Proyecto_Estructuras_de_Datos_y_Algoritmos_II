"""Red troncal de costo mínimo con Kruskal.
"""

from modelos.nodo import TipoNodo
from algoritmos.union_find import UnionFind


def kruskal(grafo):
    """Devuelve (aristas, costo_total, conectado).

    aristas      lista de objetos Arista elegidos
    costo_total  suma de sus costos
    conectado    True si las vías elegidas unen todas las bodegas y centros
    """
    # 1) Nodos de la red troncal: bodegas y centros (los puntos de entrega no).
    ids_troncales = {
        nodo.id_nodo
        for nodo in grafo.obtener_nodos()
        if nodo.tipo in (TipoNodo.BODEGA, TipoNodo.CENTRO)
    }
    n = len(ids_troncales)

    if n == 0:
        return [], 0, False

    # 2) Candidatas: solo vías activas con ambos extremos en la red troncal.
    candidatas = [
        arista
        for arista in grafo.obtener_aristas()
        if arista.activa
        and arista.origen in ids_troncales
        and arista.destino in ids_troncales
    ]

    # 3) Orden por costo ascendente (
    candidatas.sort(key=lambda arista: arista.costo)

    # 4) Elegir cada vía solo si une dos grupos distintos.
    conjuntos = UnionFind(ids_troncales)
    elegidas = []
    costo_total = 0
    for arista in candidatas:
        if conjuntos.union(arista.origen, arista.destino):
            elegidas.append(arista)
            costo_total += arista.costo
            if len(elegidas) == n - 1:  # ya está conectado, no hace falta seguir
                break

    # 5) Con n nodos, un árbol que los une necesita exactamente n - 1 vías.
    conectado = len(elegidas) == n - 1
    return elegidas, costo_total, conectado


