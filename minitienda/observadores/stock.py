from __future__ import annotations
from typing import Dict, List, Protocol
from tkinter import messagebox
from ..dominio.producto import Producto


class ObservadorStock(Protocol):
    def notificar_stock_bajo(self, producto: Producto) -> None: ...


class AlertaConsola(ObservadorStock):
    def __init__(self, umbral: int = 2) -> None:
        self.umbral = umbral

    def notificar_stock_bajo(self, producto: Producto) -> None:
        if producto.stock <= self.umbral:
            print(f"[ALERTA] Stock bajo de '{producto.nombre}': {producto.stock} u.")


class AlertaUI(ObservadorStock):
    def __init__(self, umbral: int = 2) -> None:
        self.umbral = umbral

    def notificar_stock_bajo(self, producto: Producto) -> None:
        if producto.stock <= self.umbral:
            messagebox.showwarning(
                "Alerta de stock",
                f"Stock bajo de '{producto.nombre}': {producto.stock} unidades.",
            )


class Inventario:
    def __init__(self) -> None:
        self._productos: Dict[int, Producto] = {}
        self._observadores: List[ObservadorStock] = []

    def agregar_observador(self, obs: ObservadorStock) -> None:
        self._observadores.append(obs)

    def _notificar(self, producto: Producto) -> None:
        for o in self._observadores:
            o.notificar_stock_bajo(producto)

    def registrar_producto(self, p: Producto) -> None:
        self._productos[p.id] = p
    
    
    def eliminar(self, pid: int):  # ***NUEVO***
    #Elimina un producto del inventario por su ID."""
        if pid in self._productos:
            del self._productos[pid]
        else:
            raise KeyError(f"No existe producto con id {pid}")


    def obtener(self, id_producto: int) -> Producto:
        if id_producto not in self._productos:
            raise KeyError("Producto no encontrado.")
        return self._productos[id_producto]

    def disminuir_stock(self, id_producto: int, cant: int) -> None:
        p = self.obtener(id_producto)
        p.disminuir_stock(cant)
        self._notificar(p)

    def todos(self) -> List[Producto]:
        return list(self._productos.values())