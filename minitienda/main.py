from __future__ import annotations
import tkinter as tk
from .ui.admin_panel import AdminPanel
from .ui.app import App
from .ui.login import LoginApp  # ***NUEVO***
from .repositorios.usuarios import RepoUsuarios  # ***NUEVO***
from .datos.demo import cargar_datos_demo  # <--- IMPORTANTE
from .observadores.stock import Inventario

def main() -> None:
    print("Iniciando main")
    root = tk.Tk()
    root.withdraw()
    repo_usuarios = RepoUsuarios()
    inv = Inventario()  # <--- CREA EL INVENTARIO
    cargar_datos_demo(repo_usuarios, inv)  # <--- PASA AMBOS

    print("Antes de login")
    login = LoginApp(root, repo_usuarios=repo_usuarios)
    root.wait_window(login)

    if not getattr(login, "autenticado", False):
        return  # No se autenticó, salir

    root.deiconify()
    if getattr(login.usuario_autenticado, "tipo", None) == "admin":
        from .ui.admin_panel import AdminPanel
        AdminPanel(
            root,
            repo_usuarios=repo_usuarios,
            inv=inv,
            app_class=App,
            admin_usuario=login.usuario_autenticado
        )
        root.mainloop()
    else:
        App(root, usuario_actual=login.usuario_autenticado, repo_users=repo_usuarios, inv=inv)
        root.mainloop()

if __name__ == "__main__":
    main()