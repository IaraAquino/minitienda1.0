from __future__ import annotations
from ..descuentos.estrategias import EstrategiaDescuento
from ..dominio.carrito import Carrito


class ServicioPrecios:
    def __init__(self, estrategia: EstrategiaDescuento) -> None:
        self.estrategia = estrategia

    def total_con_descuento(self, carrito: Carrito) -> float:
        bruto = carrito.total_bruto()
        return self.estrategia.aplicar(bruto)