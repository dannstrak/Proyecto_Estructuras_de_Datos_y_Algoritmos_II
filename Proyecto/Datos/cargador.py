"""Lectura y validación de nodos.csv y aristas.csv.

cargar_grafo devuelve un Grafo completo o lanza ValueError con un mensaje.
"""

import csv
import math
import os

from modelos.nodo import Nodo, TipoNodo
from modelos.arista import Arista
from modelos.grafo import Grafo

COLUMNAS_NODOS = ["id_nodo", "nombre", "tipo"]
COLUMNAS_ARISTAS = ["origen", "destino", "costo_distancia", "capacidad_max", "activa"]


def cargar_grafo(ruta_nodos, ruta_aristas):
    """Construye un Grafo nuevo a partir de los dos CSV.

    Primero registra todos los nodos y después las aristas. Solo devuelve el
    grafo si toda la carga terminó bien; si algo falla, lanza ValueError.
    """
    grafo = Grafo()
    _cargar_nodos(grafo, ruta_nodos)
    _cargar_aristas(grafo, ruta_aristas, os.path.basename(ruta_nodos))
    return grafo


# --------------------------------------------------------------------------
# Nodos
# --------------------------------------------------------------------------
def _cargar_nodos(grafo, ruta):
    archivo = os.path.basename(ruta)
    for fila, datos in _leer_filas(ruta, COLUMNAS_NODOS):
        try:
            id_nodo = _texto_obligatorio(datos, "id_nodo")
            nombre = _texto_obligatorio(datos, "nombre")
            valor_tipo = _texto_obligatorio(datos, "tipo").lower()
            try:
                tipo = TipoNodo(valor_tipo)
            except ValueError:
                validos = ", ".join(t.value for t in TipoNodo)
                raise ValueError(f"El tipo '{valor_tipo}' no es válido (use: {validos})")

            grafo.agregar_nodo(Nodo(id_nodo, nombre, tipo))
        except ValueError as error:
            raise ValueError(f"{archivo}, fila {fila}. {error}") from None


# --------------------------------------------------------------------------
# Aristas
# --------------------------------------------------------------------------
def _cargar_aristas(grafo, ruta, nombre_archivo_nodos):
    archivo = os.path.basename(ruta)
    for fila, datos in _leer_filas(ruta, COLUMNAS_ARISTAS):
        try:
            origen = _texto_obligatorio(datos, "origen")
            destino = _texto_obligatorio(datos, "destino")
            if grafo.obtener_nodo(origen) is None:
                raise ValueError(f"El origen {origen} no figura en {nombre_archivo_nodos}")
            if grafo.obtener_nodo(destino) is None:
                raise ValueError(f"El destino {destino} no figura en {nombre_archivo_nodos}")

            costo = _numero(datos, "costo_distancia", float)
            capacidad = _numero(datos, "capacidad_max", int)
            activa = _booleano(datos, "activa")

            grafo.agregar_arista(Arista(origen, destino, costo, capacidad, activa))
        except ValueError as error:
            raise ValueError(f"{archivo}, fila {fila}. {error}") from None


# --------------------------------------------------------------------------
# Utilidades de lectura y conversión
# --------------------------------------------------------------------------
def _leer_filas(ruta, columnas_requeridas):
    """Genera (número_de_fila, diccionario) y valida la cabecera.

    Usa utf-8-sig para aceptar también CSV guardados desde Excel con BOM.
    """
    archivo = os.path.basename(ruta)
    try:
        with open(ruta, newline="", encoding="utf-8-sig") as f:
            lector = csv.DictReader(f)
            if lector.fieldnames is None:
                raise ValueError(f"{archivo}. El archivo está vacío")
            lector.fieldnames = [c.strip() for c in lector.fieldnames]

            faltan = [c for c in columnas_requeridas if c not in lector.fieldnames]
            if faltan:
                raise ValueError(f"{archivo}. Faltan las columnas: {', '.join(faltan)}")

            for datos in lector:
                if None in datos:  # la fila trae más valores que columnas
                    raise ValueError(
                        f"{archivo}, fila {lector.line_num}. Hay más valores que columnas"
                    )
                yield lector.line_num, datos
    except OSError as error:
        raise ValueError(f"{archivo}. No se pudo abrir el archivo ({error.strerror})") from None
    except UnicodeDecodeError:
        raise ValueError(f"{archivo}. El archivo debe estar guardado en UTF-8") from None
    except csv.Error as error:
        raise ValueError(f"{archivo}. CSV mal formado ({error})") from None


def _texto_obligatorio(datos, columna):
    valor = datos.get(columna)
    valor = valor.strip() if valor is not None else ""
    if not valor:
        raise ValueError(f"El valor de '{columna}' está vacío")
    return valor


def _numero(datos, columna, convertir):
    texto = _texto_obligatorio(datos, columna)
    try:
        valor = convertir(texto)
    except ValueError:
        tipo = "un entero" if convertir is int else "un número"
        raise ValueError(f"'{columna}' debe ser {tipo} y se recibió '{texto}'") from None
    if not math.isfinite(valor) or valor < 0:
        raise ValueError(f"'{columna}' no puede ser negativo ni infinito (se recibió '{texto}')")
    return valor


def _booleano(datos, columna):
    # bool("false") sería True, por eso se compara el texto de forma explícita.
    texto = _texto_obligatorio(datos, columna).lower()
    if texto == "true":
        return True
    if texto == "false":
        return False
    raise ValueError(f"'{columna}' debe ser true o false y se recibió '{texto}'")
