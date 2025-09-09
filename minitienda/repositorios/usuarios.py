from __future__ import annotations
from typing import Dict, List
from ..dominio.usuario import Usuario


class RepoUsuarios:
    def __init__(self) -> None:
        self._usuarios: Dict[int, Usuario] = {}

    def agregar(self, usuario):
        """Agrega un usuario al repositorio."""
        self._usuarios[usuario.id] = usuario

    def guardar(self, u: Usuario) -> None:
        self._usuarios[u.id] = u

    def todos(self) -> List[Usuario]:
        return list(self._usuarios.values())

    def obtener(self, id_usuario: int) -> Usuario:
        if id_usuario not in self._usuarios:
            raise KeyError("Usuario no encontrado.")
        return self._usuarios[id_usuario]