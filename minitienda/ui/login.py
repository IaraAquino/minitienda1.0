
print("Importando tkinter")
import tkinter as tk
from tkinter import ttk
print("Importando messagebox y simpledialog")
from tkinter import messagebox, simpledialog
print("Importando Usuario")
from ..dominio.usuario import Usuario
print("Importando RepoUsuarios")
from ..repositorios.usuarios import RepoUsuarios

# Contraseña única para el administrador
ADMIN_PASSWORD = "1234"

class LoginApp(tk.Toplevel):
    def __init__(self, root, repo_usuarios=None):
        super().__init__(root)
        self.usuario_autenticado = None
        self.autenticado = False

        # Usa el repositorio de usuarios, o crea uno si no se pasa
        self.repo_usuarios = repo_usuarios

        self.title("Login")
        self.geometry("300x250")
        #self.transient(root)
        #self.grab_set()

        tk.Label(self, text="Usuario:").pack(pady=5)
        self.entry_usuario = tk.Entry(self)
        self.entry_usuario.pack(pady=5)

        tk.Label(self, text="Contraseña:").pack(pady=5)
        self.entry_password = tk.Entry(self, show="*")
        self.entry_password.pack(pady=5)

        tk.Button(self, text="Ingresar", command=self.verificar_login).pack(pady=10)
        tk.Button(self, text="Registrarse", command=self.registrarse).pack(pady=5)
        print("LoginApp inicializado")

    def verificar_login(self):
        usuario = self.entry_usuario.get()
        password = self.entry_password.get()

        # Validar administrador
        if password == ADMIN_PASSWORD and usuario.lower() == "admin":
            self.usuario_autenticado = Usuario(0, "admin", ADMIN_PASSWORD, "admin")
            self.autenticado = True
            self.destroy()
            return

        # Validar usuarios registrados usando el repositorio
        for u in self.repo_usuarios.todos():
            if u.nombre.lower() == usuario.lower() and u.password == password:
                self.usuario_autenticado = u
                self.autenticado = True
                self.destroy()
                return

        messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    def registrarse(self):
        win = tk.Toplevel(self)
        win.title("Registro de usuario")
        win.transient(self)
        win.grab_set()

        tk.Label(win, text="Nombre de usuario:").grid(row=0, column=0, padx=8, pady=6, sticky="e")
        ent_nombre = tk.Entry(win)
        ent_nombre.grid(row=0, column=1, padx=8, pady=6)

        tk.Label(win, text="Contraseña:").grid(row=1, column=0, padx=8, pady=6, sticky="e")
        ent_password = tk.Entry(win, show="*")
        ent_password.grid(row=1, column=1, padx=8, pady=6)

        tk.Label(win, text="Tipo de usuario:").grid(row=2, column=0, padx=8, pady=6, sticky="e")
        tipo_var = tk.StringVar(value="normal")
        cbo_tipo = ttk.Combobox(win, textvariable=tipo_var, state="readonly")
        cbo_tipo["values"] = ("normal", "estudiante", "vip")
        cbo_tipo.grid(row=2, column=1, padx=8, pady=6)
        cbo_tipo.current(0)

        def on_guardar():
            nombre = ent_nombre.get().strip()
            password = ent_password.get().strip()
            tipo = tipo_var.get()
            if not nombre or not password:
                messagebox.showerror("Error", "Datos inválidos", parent=win)
                return

            # Validar que no exista ya
            for u in self.repo_usuarios.todos():
                if u.nombre.lower() == nombre.lower():
                    messagebox.showerror("Error", "El usuario ya existe", parent=win)
                    return

            # Asignar ID único
            if self.repo_usuarios.todos():
                nuevo_id = max(u.id for u in self.repo_usuarios.todos()) + 1
            else:
                nuevo_id = 1

            nuevo_usuario = Usuario(nuevo_id, nombre, password, tipo)
            self.repo_usuarios.agregar(nuevo_usuario)
            messagebox.showinfo("Éxito", f"Usuario {nombre} registrado con éxito", parent=win)
            win.destroy()

        tk.Button(win, text="Registrar", command=on_guardar).grid(row=3, column=0, columnspan=2, pady=10)
#SOLO LOGIN TESTER
#if __name__ == "__main__":
#    root = tk.Tk()
#    app = LoginApp(root)
#    root.mainloop()
