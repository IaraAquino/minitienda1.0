import tkinter as tk
from tkinter import messagebox

class AdminPanel:
    def __init__(self, root, repo_usuarios, inv, app_class, admin_usuario):
        self.root = root
        self.repo_usuarios = repo_usuarios
        self.inv = inv
        self.app_class = app_class
        self.admin_usuario = admin_usuario
        self.catalogo_win = None  # <-- NUEVO: referencia a la ventana de catálogo
        self.ventana_admin()

    def ventana_admin(self):
        self.root.title("Panel Administrador")
        self.root.geometry("400x200")

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Button(frame, text="Usuarios registrados", width=25, command=self.ver_usuarios).pack(pady=10)
        tk.Button(frame, text="Catálogo", width=25, command=self.abrir_catalogo).pack(pady=10)

    def ver_usuarios(self):
        usuarios = "\n".join([f"{u.id} - {u.nombre} ({u.tipo})" for u in self.repo_usuarios.todos()])
        messagebox.showinfo("Usuarios registrados", usuarios if usuarios else "No hay usuarios registrados")

    def abrir_catalogo(self):
        # Si ya hay una ventana de catálogo abierta, la enfoca y no crea otra
        if self.catalogo_win is not None and self.catalogo_win.winfo_exists():
            self.catalogo_win.lift()
            self.catalogo_win.focus_force()
            return

        # Crea una nueva ventana para el catálogo
        self.catalogo_win = tk.Toplevel(self.root)
        self.catalogo_win.title("Catálogo - Admin")
        self.catalogo_win.geometry("960x560")  # Tamaño grande

        # Crea la app en la nueva ventana
        self.app_class(
            self.catalogo_win,
            usuario_actual=self.admin_usuario,
            repo_users=self.repo_usuarios,
            inv=self.inv
        )
        