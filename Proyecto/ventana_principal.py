"""Ventana principal: botones y coordinación entre los módulos del equipo."""

import tkinter as tk
from tkinter import filedialog, font, messagebox, ttk

from algoritmos.bfs import bfs
from algoritmos.dfs import dfs
from algoritmos.kruskal import kruskal
from datos.cargador import cargar_grafo
from modelos.nodo import TipoNodo

from .panel_resultados import PanelResultados
from .visualizador_grafo import COLOR, ESTILO_NODO, VisualizadorGrafo

FONDO = "#eef1f5"
CABECERA = "#1e2a3a"
ACENTO = "#2f5fd0"


def _elegir_fuente(raiz) -> str:
    disponibles = set(font.families(raiz))
    for familia in ("Segoe UI", "Helvetica Neue", "Ubuntu", "DejaVu Sans"):
        if familia in disponibles:
            return familia
    return font.nametofont("TkDefaultFont").actual("family")


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.grafo = None  # una sola red por sesión
        self.fuente = _elegir_fuente(self)

        self.title("Optimizador de red logística y distribución urbana")
        self.geometry("1180x700")
        self.minsize(980, 580)
        self.configure(background=FONDO)

        self._configurar_estilos()
        self._crear_cabecera()
        self._crear_cuerpo()
        self._habilitar(False)

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        base = (self.fuente, 10)
        negrita = (self.fuente, 10, "bold")

        estilo.configure(".", font=base, background=FONDO,
                         foreground=COLOR["texto"])
        estilo.configure("Cabecera.TFrame", background=CABECERA)
        estilo.configure("Cabecera.TLabel", background=CABECERA,
                         foreground="#ffffff")
        estilo.configure("Panel.TFrame", background="#ffffff")
        estilo.configure("Titulo.TLabel", background="#ffffff",
                         font=(self.fuente, 13, "bold"))
        estilo.configure("Nota.TLabel", background="#ffffff",
                         foreground=COLOR["suave"], font=(self.fuente, 9))
        estilo.configure("Ayuda.TLabel", foreground=COLOR["suave"],
                         font=(self.fuente, 9))

        for nombre, fondo, texto, activo in (
                ("TButton", "#ffffff", COLOR["texto"], "#dbe8ff"),
                ("Principal.TButton", ACENTO, "#ffffff", "#2650b3"),
                ("Algoritmo.TButton", "#ffffff", ACENTO, "#dbe8ff")):
            estilo.configure(nombre, background=fondo, foreground=texto,
                             bordercolor="#c3ccd8", lightcolor=fondo,
                             darkcolor=fondo, padding=(14, 7), font=negrita)
            estilo.map(nombre,
                       background=[("disabled", "#dfe3e8"), ("active", activo)],
                       foreground=[("disabled", "#8b95a1")],
                       lightcolor=[("disabled", "#dfe3e8"), ("active", activo)],
                       darkcolor=[("disabled", "#dfe3e8"), ("active", activo)])

        estilo.configure("Treeview", rowheight=28, background="#ffffff",
                         fieldbackground="#ffffff")
        estilo.configure("Treeview.Heading", font=negrita)

    def _crear_cabecera(self) -> None:
        barra = ttk.Frame(self, style="Cabecera.TFrame", padding=(14, 10))
        barra.pack(fill="x")

        ttk.Button(barra, text="Cargar red", style="Principal.TButton",
                   command=self.cargar_red).pack(side="left")

        ttk.Label(barra, text="Origen", style="Cabecera.TLabel").pack(
            side="left", padx=(24, 6))
        self.selector_origen = ttk.Combobox(barra, state="disabled", width=24)
        self.selector_origen.pack(side="left")
        ttk.Label(barra, text="Destino", style="Cabecera.TLabel").pack(
            side="left", padx=(16, 6))
        self.selector_destino = ttk.Combobox(barra, state="disabled", width=24)
        self.selector_destino.pack(side="left")

        self.boton_matriz = ttk.Button(barra, text="Ver matriz",
                                       command=self.ver_matriz)
        self.boton_matriz.pack(side="right")
        self.boton_lista = ttk.Button(barra, text="Ver lista",
                                      command=self.ver_lista)
        self.boton_lista.pack(side="right", padx=8)

    def _crear_cuerpo(self) -> None:
        cuerpo = ttk.Frame(self, padding=12)
        cuerpo.pack(fill="both", expand=True)
        cuerpo.rowconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=1)

        # Columna izquierda: algoritmos
        lateral = ttk.Frame(cuerpo)
        lateral.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        self.botones_algoritmo = []
        for texto, ayuda, accion in (
                ("BFS", "Menos tramos\norigen → destino", self.ejecutar_bfs),
                ("DFS", "Alcance y ciclos\ndesde el origen", self.ejecutar_dfs),
                ("Kruskal", "Red troncal de\ncosto mínimo",
                 self.ejecutar_kruskal)):
            boton = ttk.Button(lateral, text=texto, width=11,
                               style="Algoritmo.TButton", command=accion)
            boton.pack(fill="x")
            ttk.Label(lateral, text=ayuda, style="Ayuda.TLabel",
                      justify="center").pack(pady=(3, 16))
            self.botones_algoritmo.append(boton)

        # Centro: dibujo, barra de vista y leyenda
        centro = ttk.Frame(cuerpo, style="Panel.TFrame")
        centro.grid(row=0, column=1, sticky="nsew")
        centro.rowconfigure(1, weight=1)
        centro.columnconfigure(0, weight=1)

        self.aviso_vista = ttk.Frame(centro, style="Panel.TFrame", padding=8)
        ttk.Label(self.aviso_vista, style="Titulo.TLabel",
                  text="Vista de la red troncal (sin sentidos)").pack(side="left")
        ttk.Button(self.aviso_vista, text="Volver a la red completa",
                   command=self.ver_red_completa).pack(side="right")

        self.lienzo = VisualizadorGrafo(centro, self.fuente)
        self.lienzo.grid(row=1, column=0, sticky="nsew")
        self._crear_leyenda(centro).grid(row=2, column=0, sticky="ew")

        # Derecha: resultados
        self.panel = PanelResultados(cuerpo, self.fuente)
        self.panel.grid(row=0, column=2, sticky="nsew", padx=(12, 0))
        cuerpo.columnconfigure(2, minsize=350)
        # El panel conserva su ancho aunque la matriz tenga muchas columnas.
        self.panel.configure(width=350, height=100)
        self.panel.pack_propagate(False)

    def _crear_leyenda(self, padre) -> tk.Canvas:
        leyenda = tk.Canvas(padre, height=30, background="#ffffff",
                            highlightthickness=0)
        x = 14
        figuras = {
            TipoNodo.BODEGA: leyenda.create_rectangle,
            TipoNodo.CENTRO: None,
            TipoNodo.PUNTO_ENTREGA: leyenda.create_oval,
        }
        for tipo, (relleno, borde, nombre) in ESTILO_NODO.items():
            if figuras[tipo] is None:
                leyenda.create_polygon(
                    x - 1, 15, x + 3, 8, x + 11, 8, x + 15, 15, x + 11, 22,
                    x + 3, 22, fill=relleno, outline=borde, width=2)
            else:
                figuras[tipo](x, 8, x + 14, 22, fill=relleno, outline=borde,
                              width=2)
            item = leyenda.create_text(x + 21, 15, text=nombre, anchor="w",
                                       font=(self.fuente, 9))
            x = leyenda.bbox(item)[2] + 18

        leyenda.create_line(x, 15, x + 24, 15, fill=COLOR["cerrada"],
                            dash=(5, 4), width=2)
        leyenda.create_text(x + 30, 15, text="Vía cerrada", anchor="w",
                            font=(self.fuente, 9))
        return leyenda

    def _habilitar(self, activo: bool) -> None:
        estado = "!disabled" if activo else "disabled"
        for boton in (*self.botones_algoritmo, self.boton_lista,
                      self.boton_matriz):
            boton.state([estado])

    # ------------------------------------------------------------------
    # Carga
    # ------------------------------------------------------------------
    def _pedir_csv(self, nombre: str) -> str:
        return filedialog.askopenfilename(
            parent=self, title=f"Selecciona {nombre}",
            filetypes=[("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")])

    def cargar_red(self) -> None:
        ruta_nodos = self._pedir_csv("nodos.csv")
        if not ruta_nodos:
            return  # cancelado: se conserva la red anterior
        ruta_aristas = self._pedir_csv("aristas.csv")
        if not ruta_aristas:
            return

        try:
            grafo = cargar_grafo(ruta_nodos, ruta_aristas)
        except Exception as error:  # la ventana debe seguir funcionando
            messagebox.showerror("No se pudo cargar la red", str(error),
                                 parent=self)
            return

        self.establecer_grafo(grafo)

    def establecer_grafo(self, grafo) -> None:
        """Reemplaza la red actual y limpia selectores y resultados."""
        self.grafo = grafo
        nodos = grafo.obtener_nodos()
        self.ids = [n.id_nodo for n in nodos]
        opciones = [f"{n.id_nodo} · {n.nombre}" for n in nodos]

        for selector, preferido in (
                (self.selector_origen, TipoNodo.BODEGA),
                (self.selector_destino, TipoNodo.PUNTO_ENTREGA)):
            selector.set("")
            selector.configure(values=opciones,
                               state="readonly" if nodos else "disabled")
            if nodos:
                selector.current(next(
                    (i for i, n in enumerate(nodos) if n.tipo is preferido), 0))

        self._habilitar(bool(nodos))
        self.ver_red_completa()
        self.panel.mostrar_carga(grafo)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _seleccion(self, selector) -> str | None:
        indice = selector.current()
        return self.ids[indice] if indice >= 0 else None

    def _dibujar(self, **resaltado) -> None:
        if resaltado.get("troncal") is None:
            self.aviso_vista.grid_remove()
        else:
            self.aviso_vista.grid(row=0, column=0, sticky="ew")
        self.lienzo.dibujar_grafo(self.grafo, **resaltado)

    def ver_red_completa(self) -> None:
        self._dibujar()

    def _calcular(self, funcion, *argumentos):
        """Borra el resultado anterior y ejecuta un algoritmo del equipo."""
        self.ver_red_completa()
        try:
            return True, funcion(self.grafo, *argumentos)
        except Exception as error:
            self.panel.mostrar_error(str(error))
            messagebox.showerror("No se pudo calcular", str(error), parent=self)
            return False, None

    def ejecutar_bfs(self) -> None:
        origen = self._seleccion(self.selector_origen)
        destino = self._seleccion(self.selector_destino)
        if origen is None or destino is None:
            self.panel.mostrar_mensaje("BFS", "Elige un origen y un destino.")
            return
        correcto, ruta = self._calcular(bfs, origen, destino)
        if correcto:
            self._dibujar(ruta=ruta)
            self.panel.mostrar_bfs(origen, destino, ruta)

    def ejecutar_dfs(self) -> None:
        origen = self._seleccion(self.selector_origen)
        if origen is None:
            self.panel.mostrar_mensaje("DFS", "Elige un origen.")
            return
        correcto, datos = self._calcular(dfs, origen)
        if correcto:
            self._dibujar(alcanzables=datos["alcanzables"])
            self.panel.mostrar_dfs(origen, datos)

    def ejecutar_kruskal(self) -> None:
        correcto, resultado = self._calcular(kruskal)
        if correcto:
            aristas, costo_total, conectado = resultado
            self._dibujar(troncal=aristas)
            self.panel.mostrar_kruskal(aristas, costo_total, conectado)

    def ver_lista(self) -> None:
        self.panel.mostrar_lista(self.grafo)

    def ver_matriz(self) -> None:
        self.panel.mostrar_matriz(self.grafo)
