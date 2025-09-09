from __future__ import annotations
from dataclasses import dataclass


class TipoUsuario:
    NORMAL = "normal"
    ESTUDIANTE = "estudiante"
    VIP = "vip"


@dataclass
class Usuario:
    id: int
    nombre: str
    password: str
    tipo: str = TipoUsuario.NORMAL