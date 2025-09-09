from __future__ import annotations
from .estrategias import (
    EstrategiaDescuento,
    DescuentoNormal,
    DescuentoEstudiante,
    DescuentoVIP,
)
from ..dominio.usuario import TipoUsuario


class FabricaDescuento:
    @staticmethod
    def obtener(tipo_usuario: str) -> EstrategiaDescuento:
        return {
            TipoUsuario.ESTUDIANTE: DescuentoEstudiante(),
            TipoUsuario.VIP: DescuentoVIP(),
        }.get(tipo_usuario, DescuentoNormal())