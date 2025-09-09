from __future__ import annotations
from ..observadores.stock import Inventario
from ..dominio.carrito import Carrito
from ..pagos.base import ProcesadorPago
from .precios import ServicioPrecios


class ServicioCheckout:
    def __init__(self, inventario: Inventario) -> None:
        self.inventario = inventario

    def confirmar(self, carrito: Carrito, procesador: ProcesadorPago, srv_precios: ServicioPrecios) -> bool:
        for item in carrito.items:
            if item.cantidad > item.producto.stock:
                raise ValueError(f"Stock insuficiente de {item.producto.nombre}")

        total = srv_precios.total_con_descuento(carrito)
        ok = procesador.pagar(total)
        if not ok:
            return False

        for item in carrito.items:
            self.inventario.disminuir_stock(item.producto.id, item.cantidad)
        return True