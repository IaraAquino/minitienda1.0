from __future__ import annotations
from abc import ABC, abstractmethod
from .base import ProcesadorPago
from .efectivo import PagoEfectivo
from .tarjeta import PagoTarjeta
from .mercadoPago import PagoMercadoPago

class FabricaPago(ABC):
    @abstractmethod
    def crear_procesador(self) -> ProcesadorPago: ...


class FabricaPagoEfectivo(FabricaPago):
    def crear_procesador(self) -> ProcesadorPago:
        return PagoEfectivo()


class FabricaPagoTarjeta(FabricaPago):
    def crear_procesador(self) -> ProcesadorPago:
        return PagoTarjeta()
    
class FabricaPagoMercadoPago(FabricaPago):
    def crear_procesador(self) -> ProcesadorPago:
        return PagoMercadoPago()