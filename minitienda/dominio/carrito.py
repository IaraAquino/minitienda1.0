from __future__ import annotations
from dataclasses import dataclass
from typing import List
from .producto import Producto
from .usuario import Usuario


@dataclass
class ItemCarrito:
    producto: Producto
    cantidad: int

    @property
    def subtotal(self) -> float:
        return self.producto.precio * self.cantidad


class Carrito:
    def __init__(self, usuario: Usuario) -> None:
        self.usuario = usuario
        self._items: List[ItemCarrito] = []

    def agregar(self, producto: Producto, cantidad: int) -> None:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser positiva.")
        for it in self._items:
            if it.producto.id == producto.id:
                it.cantidad += cantidad
                return
        self._items.append(ItemCarrito(producto, cantidad))

    def quitar(self, id_producto: int) -> None:
        self._items = [it for it in self._items if it.producto.id != id_producto]

    @property
    def items(self) -> List[ItemCarrito]:
        return list(self._items)

    def total_bruto(self) -> float:
        return sum(i.subtotal for i in self._items)

    def vaciar(self) -> None:
        self._items.clear()