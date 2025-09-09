from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Producto:
    id: int
    nombre: str
    precio: float
    stock: int

    def disminuir_stock(self, cantidad: int) -> None:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser positiva.")
        if cantidad > self.stock:
            raise ValueError("Stock insuficiente.")
        self.stock -= cantidad