"""Panel derecho: resultados, mensajes, lista y matriz de adyacencia."""

import tkinter as tk
from tkinter import ttk

from .visualizador_grafo import COLOR, formatear_numero


def _unir(ids) -> str:
    return ", ".join(ids) if ids else "Ninguno"


class PanelResultados(ttk.Frame):
    def __init__(self, padre, fuente: str = "TkDefaultFont"):
        super().__init__(padre, style="Panel.TFrame", padding=14)
        self.fuente = fuente

        self.titulo = ttk.Label(self, style="Titulo.TLabel")
        self.titulo.pack(anchor="w", pady=(0, 8))

        self.cuerpo = ttk.Frame(self, style="Panel.TFrame")
        self.cuerpo.pack(fill="both", expand=True)
        self.cuerpo.rowconfigure(0, weight=1)
        self.cuerpo.columnconfigure(0, weight=1)

        self.limpiar()

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def _vaciar(self, titulo: str) -> None:
        self.titulo.config(text=titulo)
        for hijo in self.cuerpo.winfo_children():
            hijo.destroy()

    def _texto(self, titulo: str, bloques: list[tuple[str, str]]) -> None:
        """Muestra una lista de (texto, estilo) con barra de desplazamiento."""
        self._vaciar(titulo)
        caja = tk.Text(self.cuerpo, wrap="word", width=34, relief="flat",
                       borderwidth=0, highlightthickness=0, cursor="arrow",
                       background="#ffffff", foreground=COLOR["texto"],
                       font=(self.fuente, 10), padx=2, spacing1=2, spacing3=2)
        barra = ttk.Scrollbar(self.cuerpo, orient="vertical", command=caja.yview)

        def ajustar_barra(inicio, fin):  # la barra solo aparece si hace falta
            barra.set(inicio, fin)
            if float(inicio) <= 0 and float(fin) >= 1:
                barra.grid_remove()
            else:
                barra.grid()

        caja.configure(yscrollcommand=ajustar_barra)
        caja.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")

        caja.tag_configure("normal")
        caja.tag_configure("grande", font=(self.fuente, 14, "bold"), spacing3=8)
        caja.tag_configure("seccion", font=(self.fuente, 9, "bold"),
                           foreground=COLOR["suave"], spacing1=12)
        caja.tag_configure("suave", foreground=COLOR["suave"])
        caja.tag_configure("ok", foreground=COLOR["troncal"],
                           font=(self.fuente, 11, "bold"))
        caja.tag_configure("alerta", foreground=COLOR["cerrada"],
                           font=(self.fuente, 11, "bold"))

        for texto, estilo in bloques:
            caja.insert("end", texto + "\n", estilo)
        caja.configure(state="disabled")

    # ------------------------------------------------------------------
    # Vistas
    # ------------------------------------------------------------------
    def limpiar(self) -> None:
        self._texto("Resultados", [
            ("Carga una red para ver los resultados.", "suave")])

    def mostrar_mensaje(self, titulo: str, mensaje: str) -> None:
        self._texto(titulo, [(mensaje, "normal")])

    def mostrar_carga(self, grafo) -> None:
        self._texto("Red cargada", [
            (f"{grafo.cantidad_nodos()} nodos · "
             f"{grafo.cantidad_aristas()} vías", "grande"),
            ("Elige origen y destino y pulsa BFS, DFS o Kruskal.", "suave"),
        ])

    def mostrar_error(self, mensaje: str) -> None:
        self._texto("Error", [(mensaje, "alerta")])

    def mostrar_bfs(self, origen: str, destino: str, ruta: list[str]) -> None:
        bloques = [(f"De {origen} a {destino}", "suave")]
        if not ruta:
            bloques.append(("Sin ruta", "alerta"))
        else:
            tramos = len(ruta) - 1
            paradas = max(0, len(ruta) - 2)
            bloques += [
                (" → ".join(ruta), "grande"),
                ("Ruta seleccionada (menos tramos)", "seccion"),
                (f"{tramos} {'tramo' if tramos == 1 else 'tramos'}, {paradas} "
                 f"{'parada intermedia' if paradas == 1 else 'paradas intermedias'}",
                 "normal"),
                ("BFS no tiene en cuenta costos ni capacidades.", "suave"),
            ]
        self._texto("BFS", bloques)

    def mostrar_dfs(self, origen: str, datos: dict) -> None:
        componentes = [f"{i}. {', '.join(grupo)}"
                       for i, grupo in enumerate(datos["componentes"], start=1)]
        self._texto(f"DFS desde {origen}", [
            ("ALCANZABLES", "seccion"),
            (_unir(datos["alcanzables"]), "normal"),
            ("INALCANZABLES", "seccion"),
            (_unir(datos["inalcanzables"]), "normal"),
            ("AISLADOS", "seccion"),
            (_unir(datos["aislados"]), "normal"),
            (f"COMPONENTES ({len(datos['componentes'])})", "seccion"),
            ("\n".join(componentes) or "Ninguno", "normal"),
            ("¿HAY CICLO DIRIGIDO?", "seccion"),
            ("Sí, hay al menos un ciclo", "alerta") if datos["hay_ciclo"]
            else ("No hay ciclos", "ok"),
        ])

    def mostrar_kruskal(self, aristas, costo_total, conectado: bool) -> None:
        bloques = [
            (f"Costo total: {formatear_numero(costo_total)}", "grande"),
            ("Red troncal conectada", "ok") if conectado else
            ("Resultado PARCIAL: la red troncal quedó desconectada", "alerta"),
            (f"VÍAS ELEGIDAS ({len(aristas)})", "seccion"),
        ]
        bloques += [(f"{a.origen} — {a.destino}   costo "
                     f"{formatear_numero(a.costo)}", "normal") for a in aristas]
        if not aristas:
            bloques.append(("Ninguna", "normal"))
        bloques.append(("Solo se consideran bodegas, centros y vías activas.",
                        "suave"))
        self._texto("Kruskal", bloques)

    def mostrar_lista(self, grafo) -> None:
        bloques = [("Destinos de cada origen (costo, capacidad)", "suave")]
        for nodo in grafo.obtener_nodos():
            bloques.append((nodo.id_nodo, "seccion"))
            salientes = grafo.obtener_aristas_salientes(nodo.id_nodo)
            if not salientes:
                bloques.append(("Sin salidas", "suave"))
            for a in salientes:
                cerrada = "" if a.activa else "  [cerrada]"
                bloques.append((f"→ {a.destino}   ({formatear_numero(a.costo)}, "
                                f"{a.capacidad}){cerrada}",
                                "normal" if a.activa else "alerta"))
        self._texto("Lista de adyacencia", bloques)

    def mostrar_matriz(self, grafo) -> None:
        matriz = grafo.construir_matriz()
        ids = sorted(grafo.indices, key=grafo.indices.get)
        self._vaciar("Matriz de adyacencia")

        if not ids:
            ttk.Label(self.cuerpo, text="La red está vacía.",
                      style="Nota.TLabel").grid(row=0, column=0, sticky="nw")
            return

        columnas = ["origen", *[f"c{i}" for i in range(len(ids))]]
        tabla = ttk.Treeview(self.cuerpo, columns=columnas, show="headings",
                             selectmode="browse")
        tabla.heading("origen", text="O \\ D")
        tabla.column("origen", width=48, minwidth=48, stretch=False,
                     anchor="center")
        for columna, id_nodo in zip(columnas[1:], ids):
            tabla.heading(columna, text=id_nodo)
            tabla.column(columna, width=48, minwidth=48, stretch=False,
                         anchor="center")

        for fila, id_origen in enumerate(ids):
            celdas = []
            for arista in matriz[fila]:
                if arista is None:          # sin conexión
                    celdas.append("—")
                elif arista.activa:         # un costo 0 se muestra como 0
                    celdas.append(formatear_numero(arista.costo))
                else:
                    celdas.append(f"{formatear_numero(arista.costo)} ✕")
            tabla.insert("", "end", values=[id_origen, *celdas])

        vertical = ttk.Scrollbar(self.cuerpo, orient="vertical",
                                 command=tabla.yview)
        horizontal = ttk.Scrollbar(self.cuerpo, orient="horizontal",
                                   command=tabla.xview)
        tabla.configure(yscrollcommand=vertical.set,
                        xscrollcommand=horizontal.set)
        tabla.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        ttk.Label(self.cuerpo, style="Nota.TLabel", justify="left",
                  text="Fila = origen · columna = destino\nValor = costo\n"
                       "— sin conexión\n✕ vía cerrada").grid(
            row=2, column=0, sticky="w", pady=(10, 0))
