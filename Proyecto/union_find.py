"""Conjuntos disjuntos (Union-Find) para Kruskal.

Cada ID empieza como su propio conjunto. Con find sabemos a qué conjunto
pertenece un ID y con union fusionamos dos conjuntos.
"""


class UnionFind:
    def __init__(self, ids):
        # Cada ID es su propio padre (raíz de su conjunto).
        self._padre = {id_nodo: id_nodo for id_nodo in ids}
        # Altura aproximada de cada árbol, para unir el pequeño bajo el grande.
        self._rango = {id_nodo: 0 for id_nodo in self._padre}

    def find(self, id_nodo):
        """Devuelve la raíz del conjunto de id_nodo (con compresión de caminos)."""
        if id_nodo not in self._padre:
            raise ValueError(f"El ID {id_nodo} no está en el conjunto")

        # 1) Subir hasta la raíz.
        raiz = id_nodo
        while self._padre[raiz] != raiz:
            raiz = self._padre[raiz]

        # 2) Compresión: todos los del camino pasan a apuntar directo a la raíz.
        while self._padre[id_nodo] != raiz:
            siguiente = self._padre[id_nodo]
            self._padre[id_nodo] = raiz
            id_nodo = siguiente

        return raiz

    def union(self, a, b):
        """Une los conjuntos de a y b.

        Devuelve True si eran conjuntos distintos (se unieron) y False si ya
        estaban juntos, para que Kruskal descarte esa vía.
        """
        raiz_a = self.find(a)
        raiz_b = self.find(b)
        if raiz_a == raiz_b:
            return False

        # Unión por rango: el árbol más bajo cuelga del más alto.
        if self._rango[raiz_a] < self._rango[raiz_b]:
            raiz_a, raiz_b = raiz_b, raiz_a
        self._padre[raiz_b] = raiz_a
        if self._rango[raiz_a] == self._rango[raiz_b]:
            self._rango[raiz_a] += 1
        return True

