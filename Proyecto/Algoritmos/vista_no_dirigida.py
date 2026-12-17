"""Vista no dirigida de un Grafo.

Grafo guarda las aristas en un solo sentido (origen -> destino). Como el
proyecto trabaja con grafos no dirigidos, aqui se construye la vecindad
simetrica sin importar si se cargo una o las dos direcciones de cada arista.
"""

from modelos.grafo import Grafo
from modelos.nodo import Nodo


def construir_vecindad(grafo: Grafo,
                       ordenar: bool = False) -> dict[str, list[str]]:
    """Devuelve {id_nodo: [ids vecinos]} tratando el grafo como no dirigido.

    - Solo se consideran aristas activas.
    - Una conexion existe si al menos un sentido esta activo.
    - A->B y B->A cuentan como una sola conexion (sin duplicados).
    - Orden: primero las aristas salientes (como en la lista de adyacencia),
      luego las entrantes que falten. Con ordenar=True, alfabetico.
    - Los nodos conservan el orden de insercion del grafo.
    """
    vecindad: dict[str, list[str]] = {id_nodo: [] for id_nodo in grafo.nodos}

    for id_nodo in grafo.nodos:
        for arista in grafo.obtener_aristas_salientes(id_nodo):
            if arista.activa and arista.destino not in vecindad[id_nodo]:
                vecindad[id_nodo].append(arista.destino)

    for id_nodo in grafo.nodos:
        for arista in grafo.obtener_aristas_salientes(id_nodo):
            if arista.activa and arista.origen not in vecindad[arista.destino]:
                vecindad[arista.destino].append(arista.origen)

    if ordenar:
        for id_nodo in vecindad:
            vecindad[id_nodo].sort()

    return vecindad


def validar_inicio(grafo: Grafo, inicio: str | Nodo | None) -> str:
    """Valida el nodo inicial y devuelve su id.

    inicio=None toma el primer nodo del grafo. Acepta un id o un Nodo.
    """
    if grafo.cantidad_nodos() == 0:
        raise ValueError("El grafo está vacío.")

    if inicio is None:
        return next(iter(grafo.nodos))

    if isinstance(inicio, Nodo):
        inicio = inicio.id_nodo

    if inicio not in grafo.nodos:
        raise ValueError(f"El nodo '{inicio}' no existe en el grafo.")

    return inicio

