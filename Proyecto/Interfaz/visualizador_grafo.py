"""Dibujo de la red sobre un Canvas de Tkinter."""

import math
import tkinter as tk

from modelos.nodo import TipoNodo

COLOR = {
    "fondo": "#ffffff",
    "texto": "#1f2933",
    "suave": "#6b7785",
    "via": "#8794a3",
    "cerrada": "#c2410c",
    "ruta": "#e8590c",
    "troncal": "#0f8a5f",
    "apagado": "#d5dbe2",
    "alcanzable": "#e8590c",
}

# tipo -> (relleno, borde, nombre visible)
ESTILO_NODO = {
    TipoNodo.BODEGA: ("#dbe8ff", "#2f5fd0", "Bodega"),
    TipoNodo.CENTRO: ("#efe3ff", "#7443c9", "Centro"),
    TipoNodo.PUNTO_ENTREGA: ("#d9f5ea", "#12805c", "Punto de entrega"),
}

RADIO = 24


def formatear_numero(valor) -> str:
    """4.0 -> '4'; 2.5 -> '2.5'."""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


class VisualizadorGrafo(tk.Canvas):
    def __init__(self, padre, fuente: str = "TkDefaultFont"):
        super().__init__(padre, background=COLOR["fondo"], highlightthickness=0,
                         width=560, height=480)
        self.fuente = fuente
        self.grafo = None
        self._opciones: dict = {}
        self._radio = RADIO
        self.bind("<Configure>", lambda _evento: self._redibujar())

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------
    def dibujar_grafo(self, grafo, ruta=None, troncal=None,
                      alcanzables=None) -> None:
        """Dibuja la red. Cada llamada reemplaza los resaltados anteriores.

        ruta         lista de IDs del BFS
        troncal      lista de Aristas de Kruskal (activa la vista sin flechas)
        alcanzables  lista de IDs alcanzados por el DFS
        """
        self.grafo = grafo
        self._opciones = {"ruta": ruta, "troncal": troncal,
                          "alcanzables": alcanzables}
        self._redibujar()

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def _tamano(self) -> tuple[int, int]:
        ancho, alto = self.winfo_width(), self.winfo_height()
        if ancho <= 1:  # la ventana todavía no se ha mostrado
            ancho, alto = int(self["width"]), int(self["height"])
        return ancho, alto

    def _redibujar(self) -> None:
        self.delete("all")
        ancho, alto = self._tamano()

        if self.grafo is None or not self.grafo.obtener_nodos():
            mensaje = ("Sin red cargada\nPulsa «Cargar red» para empezar"
                       if self.grafo is None else "La red está vacía")
            self.create_text(ancho / 2, alto / 2, text=mensaje, justify="center",
                             fill=COLOR["suave"], font=(self.fuente, 13))
            return

        nodos = self.grafo.obtener_nodos()
        # Con muchos nodos los círculos se reducen para no encimarse.
        self._radio = max(13, min(RADIO, int(min(ancho, alto) * 1.3 / len(nodos))))
        posiciones = self._posiciones(nodos, ancho, alto)

        ruta = self._opciones.get("ruta") or []
        tramos = set(zip(ruta, ruta[1:]))
        troncal = self._opciones.get("troncal")
        elegidas = ({(a.origen, a.destino) for a in troncal}
                    if troncal is not None else set())

        aristas = self.grafo.obtener_aristas()
        pares = {(a.origen, a.destino) for a in aristas}

        # Las resaltadas se dibujan al final para quedar encima.
        def resaltada(a):
            return (a.origen, a.destino) in tramos | elegidas

        etiquetas = []
        for arista in sorted(aristas, key=resaltada):
            par = (arista.origen, arista.destino)
            color, grosor = COLOR["via"], 1.8
            flecha = True
            if troncal is not None:
                flecha = False
                if par in elegidas:
                    color, grosor = COLOR["troncal"], 5
                else:
                    color = COLOR["apagado"]
            elif par in tramos:
                color, grosor = COLOR["ruta"], 4.5
            elif not arista.activa:
                color = COLOR["cerrada"]

            curva = 34 if (par[1], par[0]) in pares and par[0] != par[1] else 0
            punto = self._dibujar_via(posiciones[arista.origen],
                                      posiciones[arista.destino], curva,
                                      color, grosor, arista.activa, flecha,
                                      par[0] == par[1], (ancho / 2, alto / 2))

            # En la vista troncal solo se rotulan las vías elegidas.
            if troncal is None or par in elegidas:
                destacada = resaltada(arista)
                texto = (f"costo {formatear_numero(arista.costo)} · "
                         f"cap {arista.capacidad}")
                if not arista.activa:
                    texto += " · cerrada"
                etiquetas.append((punto, texto,
                                  color if destacada or not arista.activa
                                  else COLOR["texto"], destacada))

        self._dibujar_nodos(nodos, posiciones)
        for (x, y), texto, color, destacada in etiquetas:
            self._etiqueta(x, y, texto, color, destacada)

    def _posiciones(self, nodos, ancho, alto) -> dict[str, tuple[float, float]]:
        margen_x, margen_y = 80, 70
        con_xy = [n for n in nodos if n.x is not None and n.y is not None]
        sin_xy = [n for n in nodos if n.x is None or n.y is None]
        posiciones = {}

        if con_xy:  # escala las coordenadas para que quepan en el lienzo
            min_x = min(n.x for n in con_xy)
            min_y = min(n.y for n in con_xy)
            rango_x = max(n.x for n in con_xy) - min_x
            rango_y = max(n.y for n in con_xy) - min_y
            for n in con_xy:
                fx = (n.x - min_x) / rango_x if rango_x else 0.5
                fy = (n.y - min_y) / rango_y if rango_y else 0.5
                posiciones[n.id_nodo] = (margen_x + fx * (ancho - 2 * margen_x),
                                         margen_y + fy * (alto - 2 * margen_y))

        cx, cy = ancho / 2, alto / 2
        rx = max(ancho / 2 - margen_x, 40)
        ry = max(alto / 2 - margen_y, 40)
        total = len(sin_xy)
        for i, n in enumerate(sin_xy):
            if total == 1 and not con_xy:
                posiciones[n.id_nodo] = (cx, cy)
                continue
            angulo = -math.pi / 2 + 2 * math.pi * i / total
            posiciones[n.id_nodo] = (cx + rx * math.cos(angulo),
                                     cy + ry * math.sin(angulo))
        return posiciones

    def _dibujar_via(self, p1, p2, curva, color, grosor, activa, flecha,
                     es_bucle, centro):
        """Dibuja una vía y devuelve el punto donde va su etiqueta."""
        estilo = {"fill": color, "width": grosor, "smooth": True}
        if not activa:
            estilo["dash"] = (7, 5)
        if flecha:
            estilo.update(arrow=tk.LAST, arrowshape=(12, 14, 5))
        r = self._radio

        if es_bucle:
            x, y = p1
            signo = -1 if y <= centro[1] else 1
            self.create_line(x - r * 0.6, y + signo * r * 0.8,
                             x - r * 1.6, y + signo * r * 2.7,
                             x + r * 1.6, y + signo * r * 2.7,
                             x + r * 0.6, y + signo * r * 0.9, **estilo)
            return x, y + signo * r * 2.4

        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        largo = math.hypot(dx, dy) or 1
        # Punto de control: desplazado hacia un lado si hay vía de regreso.
        mx = (x1 + x2) / 2 - dy / largo * curva * 2
        my = (y1 + y2) / 2 + dx / largo * curva * 2

        def borde(origen, hacia, distancia):
            vx, vy = hacia[0] - origen[0], hacia[1] - origen[1]
            n = math.hypot(vx, vy) or 1
            return origen[0] + vx / n * distancia, origen[1] + vy / n * distancia

        inicio = borde(p1, (mx, my), r + 1)
        fin = borde(p2, (mx, my), r + 3)
        puntos = [*inicio, mx, my, *fin] if curva else [*inicio, *fin]
        self.create_line(*puntos, **estilo)

        if curva:
            return (0.25 * inicio[0] + 0.5 * mx + 0.25 * fin[0],
                    0.25 * inicio[1] + 0.5 * my + 0.25 * fin[1])
        # Un poco antes de la mitad para que las diagonales que se cruzan
        # no encimen sus rótulos.
        return x1 + dx * 0.45, y1 + dy * 0.45

    def _etiqueta(self, x, y, texto, color, destacada) -> None:
        peso = "bold" if destacada else "normal"
        item = self.create_text(x, y, text=texto, fill=color,
                                font=(self.fuente, 9, peso))
        x1, y1, x2, y2 = self.bbox(item)
        fondo = self.create_rectangle(x1 - 4, y1 - 1, x2 + 4, y2 + 1,
                                      fill=COLOR["fondo"],
                                      outline=color if destacada else "#e3e7ec")
        self.tag_lower(fondo, item)

    def _dibujar_nodos(self, nodos, posiciones) -> None:
        ruta = set(self._opciones.get("ruta") or [])
        alcanzables = self._opciones.get("alcanzables")
        troncal = self._opciones.get("troncal")
        r = self._radio

        for nodo in nodos:
            x, y = posiciones[nodo.id_nodo]
            relleno, borde, _ = ESTILO_NODO[nodo.tipo]
            texto, grosor, halo = COLOR["texto"], 2, None

            if nodo.id_nodo in ruta:
                halo = COLOR["ruta"]
            if alcanzables is not None:
                if nodo.id_nodo in alcanzables:
                    halo = COLOR["alcanzable"]
                else:
                    relleno, borde, texto = "#f1f3f5", "#aab2bd", COLOR["suave"]
            if troncal is not None and nodo.tipo is TipoNodo.PUNTO_ENTREGA:
                relleno, borde, texto = "#f1f3f5", "#c5ccd4", COLOR["suave"]

            if halo:
                self._forma(nodo.tipo, x, y, r + 6, "", halo, 3)
            self._forma(nodo.tipo, x, y, r, relleno, borde, grosor)
            self.create_text(x, y, text=nodo.id_nodo, fill=texto,
                             font=(self.fuente, 10 if r >= 18 else 8, "bold"))
            self.create_text(x, y + r + 15, text=nodo.nombre,
                             fill=COLOR["suave"], font=(self.fuente, 9))

    def _forma(self, tipo, x, y, r, relleno, borde, grosor) -> None:
        """Bodega = cuadrado, centro = hexágono, punto de entrega = círculo."""
        estilo = {"fill": relleno, "outline": borde, "width": grosor}
        if tipo is TipoNodo.BODEGA:
            lado = r * 0.92
            self.create_rectangle(x - lado, y - lado, x + lado, y + lado, **estilo)
        elif tipo is TipoNodo.CENTRO:
            puntos = []
            for i in range(6):
                angulo = math.pi / 3 * i
                puntos += [x + r * 1.1 * math.cos(angulo),
                           y + r * 1.1 * math.sin(angulo)]
            self.create_polygon(puntos, **estilo)
        else:
            self.create_oval(x - r, y - r, x + r, y + r, **estilo)
