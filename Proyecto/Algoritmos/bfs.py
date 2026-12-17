"""Recorrido BFS con tabla paso a paso y reconstruccion de rutas."""

from collections import deque
from dataclasses import dataclass

from modelos.grafo import Grafo
from modelos.nodo import Nodo

from .vista_no_dirigida import construir_vecindad, validar_inicio

# (clave del diccionario de cada fila, titulo de la columna)
COLUMNAS_TABLA_BFS = (
    ("paso", "Pasos"),
    ("fo", "FO"),
    ("accion", "Acción"),
    ("fi", "FI"),
)


def formatear_ruta(ruta: list[str] | None, separador: str = "-") -> str:
    """['S', 'B', 'G'] -> 'S-B-G'. Si no hay ruta devuelve 'Sin ruta'."""
    if not ruta:
        return "Sin ruta"
    return separador.join(ruta)


@dataclass
class ResultadoBFS:
    inicio: str
    orden_visita: list[str]
    distancias: dict[str, int]            # solo nodos alcanzados
    padres: dict[str, str | None]         # el inicio tiene padre None
    tabla: list[dict]                     # filas de la tabla BFS
    aristas_arbol: list[tuple[str, str]]  # (padre, hijo), para resaltar
    no_alcanzados: list[str]

    def ruta_a(self, destino: str) -> list[str] | None:
        """Ruta mas corta (en aristas) desde el inicio hasta destino."""
        if destino not in self.distancias:
            return None

        ruta = []
        actual: str | None = destino
        while actual is not None:
            ruta.append(actual)
            actual = self.padres[actual]

        ruta.reverse()
        return ruta

    def rutas(self) -> list[dict]:
        """Una fila por cada nodo alcanzado, en orden de descubrimiento."""
        filas = []
        for destino in self.orden_visita:
            ruta = self.ruta_a(destino)
            filas.append({
                "destino": destino,
                "distancia": self.distancias[destino],
                "ruta": ruta,
                "texto": formatear_ruta(ruta),
            })
        return filas


class BFS:
    def __init__(self, grafo: Grafo, ordenar_vecinos: bool = False):
        self.grafo = grafo
        self.ordenar_vecinos = ordenar_vecinos

    def ejecutar(self, inicio: str | Nodo | None = None) -> ResultadoBFS:
        """Ejecuta BFS desde 'inicio' (None = primer nodo del grafo).

        Filas de la tabla (una por evento):
          paso, fo (frente de la cola), accion, fi (final de la cola),
          cola (contenido completo), evento ('descubre'/'termina'),
          vertice y distancia.
        """
        inicio = validar_inicio(self.grafo, inicio)
        vecindad = construir_vecindad(self.grafo, self.ordenar_vecinos)

        cola = deque([inicio])
        distancias = {inicio: 0}
        padres: dict[str, str | None] = {inicio: None}
        orden = [inicio]
        aristas_arbol: list[tuple[str, str]] = []
        tabla: list[dict] = []

        def registrar(evento: str, vertice: str, accion: str) -> None:
            tabla.append({
                "paso": len(tabla) + 1,
                "fo": cola[0] if cola else None,
                "accion": accion,
                "fi": cola[-1] if cola else None,
                "cola": list(cola),
                "evento": evento,
                "vertice": vertice,
                "distancia": distancias.get(vertice),
            })

        registrar("descubre", inicio, f"Descubre {inicio}, d = 0")

        while cola:
            u = cola[0]

            for v in vecindad[u]:
                if v not in distancias:
                    distancias[v] = distancias[u] + 1
                    padres[v] = u
                    orden.append(v)
                    aristas_arbol.append((u, v))
                    cola.append(v)
                    registrar("descubre", v,
                              f"Descubre {v}, d = {distancias[v]}")

            cola.popleft()
            registrar("termina", u, f"Termina {u}: sale de la cola")

        no_alcanzados = [n for n in self.grafo.nodos if n not in distancias]

        return ResultadoBFS(inicio, orden, distancias, padres, tabla,
                            aristas_arbol, no_alcanzados)

    def ruta_entre(self, origen: str, destino: str) -> dict:
        """Ruta mas corta entre dos vertices (ejecuta BFS desde origen)."""
        if destino not in self.grafo.nodos:
            raise ValueError(f"El nodo '{destino}' no existe en el grafo.")

        resultado = self.ejecutar(origen)
        origen = resultado.inicio
        ruta = resultado.ruta_a(destino)
        distancia = len(ruta) - 1 if ruta else None

        return {
            "origen": origen,
            "destino": destino,
            "alcanzable": ruta is not None,
            "distancia": distancia,
            "etiqueta": f"d{origen}{destino} = {distancia}",
            "ruta": ruta,
            "texto": formatear_ruta(ruta),
        }



# --------------------------------------------------------------------------
# Función para la interfaz: bfs(grafo, origen, destino)
# Respeta el sentido de cada vía (usa obtener_vecinos, que omite las cerradas).
# --------------------------------------------------------------------------
def bfs(grafo: Grafo, origen: str, destino: str) -> list[str]:
    """Ruta dirigida con menos tramos. Devuelve [] si no hay camino."""
    for id_nodo in (origen, destino):
        if grafo.obtener_nodo(id_nodo) is None:
            raise ValueError(f"El nodo '{id_nodo}' no existe en el grafo.")

    padres: dict[str, str | None] = {origen: None}
    cola = deque([origen])

    while cola and destino not in padres:
        u = cola.popleft()
        for v in grafo.obtener_vecinos(u):
            if v not in padres:
                padres[v] = u
                cola.append(v)

    if destino not in padres:
        return []

    ruta = []
    actual: str | None = destino
    while actual is not None:
        ruta.append(actual)
        actual = padres[actual]
    ruta.reverse()
    return ruta
