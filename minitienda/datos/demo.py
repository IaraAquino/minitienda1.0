from __future__ import annotations
from ..repositorios.usuarios import RepoUsuarios
from ..observadores.stock import Inventario
from ..dominio.producto import Producto
from ..dominio.usuario import Usuario, TipoUsuario


def cargar_datos_demo(repo_users: RepoUsuarios, inv: Inventario) -> None:
    repo_users.guardar(Usuario(1, "Ana", "clave1", TipoUsuario.ESTUDIANTE))
    repo_users.guardar(Usuario(2, "Bruno", "clave2", TipoUsuario.VIP))
    repo_users.guardar(Usuario(3, "Carla", "clave3", TipoUsuario.NORMAL))

    inv.registrar_producto(Producto(101, 'Notebook 14"', 1200_000.0, 3))
    inv.registrar_producto(Producto(102, "Mouse inalámbrico", 25_000.0, 10))
    inv.registrar_producto(Producto(103, "Auriculares", 45_000.0, 2))