from __future__ import annotations
from typing import Protocol


class EstrategiaDescuento(Protocol):
    def aplicar(self, monto: float) -> float: ...


class DescuentoNormal:
    def aplicar(self, monto: float) -> float:
        return monto


class DescuentoEstudiante:
    def aplicar(self, monto: float) -> float:
        return monto * 0.85  # 15% off


class DescuentoVIP:
    def aplicar(self, monto: float) -> float:
        return monto * 0.80  # 20% off