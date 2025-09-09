from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox

from ..repositorios.usuarios import RepoUsuarios
from ..observadores.stock import Inventario, AlertaConsola, AlertaUI
from ..datos.demo import cargar_datos_demo
from ..dominio.usuario import Usuario
from ..dominio.carrito import Carrito
from ..descuentos.fabrica import FabricaDescuento
from ..servicios.precios import ServicioPrecios
from ..servicios.checkout import ServicioCheckout
from ..pagos.fabricas import FabricaPagoEfectivo, FabricaPagoTarjeta, FabricaPagoMercadoPago
from ..dominio.producto import Producto
from ..dominio import comprobante



class App:
    def __init__(self, root, usuario_actual=None, repo_users=None, inv=None):
        self.root = root
        self.usuario_actual = usuario_actual
        self.repo_users = repo_users
        self.inv = inv or Inventario()

        # Solo inicializa el inventario y carga datos demo si NO se recibió uno
        if inv is None:
            self.inv = Inventario()
            self.inv.agregar_observador(AlertaConsola(umbral=2))
            self.inv.agregar_observador(AlertaUI(umbral=2))
            cargar_datos_demo(self.repo_users, self.inv)
        else:
            # Si ya recibiste un inventario, solo agrega los observadores si hace falta
            self.inv.agregar_observador(AlertaConsola(umbral=2))
            self.inv.agregar_observador(AlertaUI(umbral=2))

        # Estado
        self.carrito = Carrito(self.usuario_actual)

        # UI
        self._build_layout()
        self._cargar_usuarios()
        self._refrescar_catalogo()
        self._refrescar_carrito()
    # ------------------ UI helpers ------------------
    def _build_layout(self) -> None:
        # Panel superior: usuario + medios de pago
        top_usuario = ttk.Frame(self.root, padding=10)
        top_usuario.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top_usuario, text="Usuario:").pack(side=tk.LEFT)
        self.cbo_usuario = ttk.Combobox(top_usuario, state="readonly", width=28)
        self.cbo_usuario.pack(side=tk.LEFT, padx=6)
        self.cbo_usuario.bind("<<ComboboxSelected>>", self._on_usuario_cambiado)

        #ttk.Label(top, text="Medio de pago:").pack(side=tk.LEFT, padx=(20, 4))
        #self.pay_var = tk.StringVar(value="efectivo")
        #ttk.Radiobutton(top, text="Efectivo", variable=self.pay_var, value="efectivo").pack(side=tk.LEFT)
        #ttk.Radiobutton(top, text="Tarjeta", variable=self.pay_var, value="tarjeta").pack(side=tk.LEFT, padx=4)
        #ttk.Radiobutton(top, text="Mercado pago", variable=self.pay_var, value="tarjeta").pack(side=tk.LEFT, padx=4)
       

        # Panel central dividido: catálogo | carrito
        center = ttk.Frame(self.root, padding=10)
        center.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Catálogo
        frm_cat = ttk.LabelFrame(center, text="Catálogo", padding=10)
        frm_cat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        cols = ("id", "nombre", "precio", "stock")
        self.tree_cat = ttk.Treeview(frm_cat, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_cat.heading(c, text=c.capitalize())
        self.tree_cat.column("id", width=70, anchor=tk.CENTER)
        self.tree_cat.column("nombre", width=300)
        self.tree_cat.column("precio", width=120, anchor=tk.E)
        self.tree_cat.column("stock", width=80, anchor=tk.CENTER)
        self.tree_cat.pack(fill=tk.BOTH, expand=True)

        frm_add = ttk.Frame(frm_cat)
        frm_add.pack(fill=tk.X, pady=6)
        ttk.Label(frm_add, text="Cantidad:").pack(side=tk.LEFT)
        self.spn_cant = tk.Spinbox(frm_add, from_=1, to=100, width=5)
        self.spn_cant.pack(side=tk.LEFT, padx=6)
        ttk.Button(frm_add, text="Agregar al carrito", command=self._agregar_al_carrito).pack(side=tk.LEFT, padx=6)
        
        # Solo mostrar los botones de ABM si es admin
        if getattr(self.usuario_actual, "tipo", None) == "admin":
            ttk.Button(frm_add, text="Nuevo producto", command=self._abrir_dialogo_nuevo_producto).pack(side=tk.LEFT, padx=6)
            ttk.Button(frm_add, text="Editar producto", command=self.editar_producto).pack(side=tk.LEFT, padx=6)
            ttk.Button(frm_add, text="Eliminar producto", command=self.eliminar_producto).pack(side=tk.LEFT, padx=6)
        
        
        #Nuevo boton(agregar producto)
        #ttk.Button(frm_add, text="Nuevo producto", command=self._abrir_dialogo_nuevo_producto).pack(side=tk.LEFT, padx=6)
        
        # Botón Editar ***NUEVO***
        #ttk.Button(frm_add, text="Editar producto", command=self.editar_producto).pack(side=tk.LEFT, padx=6)

        # Botón Eliminar ***NUEVO***
        #ttk.Button(frm_add, text="Eliminar producto", command=self.eliminar_producto).pack(side=tk.LEFT, padx=6)
        

        # Carrito
        frm_cart = ttk.LabelFrame(center, text="Carrito", padding=10)
        frm_cart.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        cols_c = ("id", "nombre", "cant", "precio", "subtotal")
        self.tree_cart = ttk.Treeview(frm_cart, columns=cols_c, show="headings", height=14)
        for c in cols_c:
            self.tree_cart.heading(c, text=c.capitalize())
        self.tree_cart.column("id", width=70, anchor=tk.CENTER)
        self.tree_cart.column("nombre", width=260)
        self.tree_cart.column("cant", width=60, anchor=tk.CENTER)
        self.tree_cart.column("precio", width=100, anchor=tk.E)
        self.tree_cart.column("subtotal", width=120, anchor=tk.E)
        self.tree_cart.pack(fill=tk.BOTH, expand=True)

        frm_cart_btns = ttk.Frame(frm_cart)
        frm_cart_btns.pack(fill=tk.X, pady=6)
        ttk.Button(frm_cart_btns, text="Quitar seleccionado", command=self._quitar_del_carrito).pack(side=tk.LEFT)
        ttk.Button(frm_cart_btns, text="Vaciar", command=self._vaciar_carrito).pack(side=tk.LEFT, padx=6)

        # Panel inferior: totales + pagar
        bottom = ttk.Frame(self.root, padding=10)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)

        self.lbl_bruto = ttk.Label(bottom, text="Total bruto: $0,00")
        self.lbl_bruto.pack(side=tk.LEFT)
        self.lbl_desc = ttk.Label(bottom, text="Descuento: $0,00")
        self.lbl_desc.pack(side=tk.LEFT, padx=14)
        self.lbl_neto = ttk.Label(bottom, text="Total a pagar: $0,00")
        self.lbl_neto.pack(side=tk.LEFT, padx=14)

       # ttk.Button(bottom, text="Pagar", command=self._pagar).pack(side=tk.RIGHT)
        ttk.Button(bottom, text="Continuar", command=self._mostrar_popup_pago).pack(side=tk.RIGHT)

    def _cargar_usuarios(self) -> None:
        if getattr(self.usuario_actual, "tipo", None) == "admin":
            # Admin: puede elegir cualquier usuario
            opciones = [f"{u.id} - {u.nombre} ({u.tipo})" for u in self.repo_users.todos()]
            self.cbo_usuario["values"] = opciones
            if opciones:
                self.cbo_usuario.current(0)
            self.cbo_usuario.config(state="readonly")
        else:
            # Usuario común: solo su propio nombre, no editable
            opcion = f"{self.usuario_actual.id} - {self.usuario_actual.nombre} ({self.usuario_actual.tipo})"
            self.cbo_usuario["values"] = [opcion]
            self.cbo_usuario.current(0)
            self.cbo_usuario.config(state="disabled")

    def _on_usuario_cambiado(self, _evt=None) -> None:
        sel = self.cbo_usuario.get().split(" - ")[0]
        uid = int(sel)
        self.usuario_actual = self.repo_users.obtener(uid)
        self.carrito.usuario = self.usuario_actual
        self._refrescar_totales()

    def _refrescar_catalogo(self) -> None:
        for r in self.tree_cat.get_children():
            self.tree_cat.delete(r)
        for p in self.inv.todos():
            self.tree_cat.insert("", tk.END, values=(p.id, p.nombre, f"${p.precio:,.2f}", p.stock))

    def _refrescar_carrito(self) -> None:
        for r in self.tree_cart.get_children():
            self.tree_cart.delete(r)
        for it in self.carrito.items:
            self.tree_cart.insert(
                "", tk.END,
                values=(
                    it.producto.id,
                    it.producto.nombre,
                    it.cantidad,
                    f"${it.producto.precio:,.2f}",
                    f"${it.subtotal:,.2f}",
                ),
            )
        self._refrescar_totales()

    def _refrescar_totales(self) -> None:
        bruto = self.carrito.total_bruto()
        estrategia = FabricaDescuento.obtener(self.carrito.usuario.tipo)
        srv_prec = ServicioPrecios(estrategia)
        neto = srv_prec.total_con_descuento(self.carrito)
        desc = bruto - neto
        self.lbl_bruto.config(text=f"Total bruto: ${bruto:,.2f}")
        self.lbl_desc.config(text=f"Descuento ({self.carrito.usuario.tipo}): ${desc:,.2f}")
        self.lbl_neto.config(text=f"Total a pagar: ${neto:,.2f}")

    # ------------------ Eventos/acciones ------------------
    def _on_usuario_cambiado(self, _evt=None) -> None:
        try:
            sel = self.cbo_usuario.get().split(" - ")[0]
            uid = int(sel)
            self.usuario_actual = self.repo_users.obtener(uid)
            self.carrito.usuario = self.usuario_actual
            self._refrescar_totales()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cambiar el usuario: {e}")

    def _agregar_al_carrito(self) -> None:
        sel = self.tree_cat.focus()
        if not sel:
            messagebox.showwarning("Selección requerida", "Seleccione un producto del catálogo.")
            return
        try:
            pid = int(self.tree_cat.item(sel, "values")[0])
            cant = int(self.spn_cant.get())
            prod = self.inv.obtener(pid)
            if cant > prod.stock:
                messagebox.showwarning("Stock insuficiente", "No hay stock suficiente para esa cantidad.")
                return
            self.carrito.agregar(prod, cant)
            self._refrescar_carrito()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _quitar_del_carrito(self) -> None:
        sel = self.tree_cart.focus()
        if not sel:
            return
        pid = int(self.tree_cart.item(sel, "values")[0])
        self.carrito.quitar(pid)
        self._refrescar_carrito()

    def _vaciar_carrito(self) -> None:
        self.carrito.vaciar()
        self._refrescar_carrito()

    # ------------------ POPUP PAGO ------------------
    #NUEVO METODO

    def _mostrar_popup_pago(self):
        if not self.carrito.items:
            messagebox.showinfo("Carrito vacío", "Agregue productos antes de pagar.")
            return
        top = tk.Toplevel(self.root)
        top.title("Finalizar compra")
        top.geometry("400x250")
        top.resizable(False, False)

      

        total_frame = ttk.LabelFrame(top, text="Resumen de compra", padding=10)
        total_frame.pack(fill=tk.X, pady=10, padx=10)
        ttk.Label(total_frame, text="Total a pagar:").pack(side=tk.LEFT, padx=(5,2))
        estrategia = FabricaDescuento.obtener(self.carrito.usuario.tipo)
        srv_prec = ServicioPrecios(estrategia)
        total_con_descuento = srv_prec.total_con_descuento(self.carrito)
        self.total_var = tk.StringVar(value=f"${total_con_descuento:,.2f}")
        ttk.Label(total_frame, textvariable=self.total_var, font=("Arial", 12, "bold")).pack(side=tk.LEFT)

        pago_frame = ttk.LabelFrame(top, text="Medio de pago", padding=10)
        pago_frame.pack(fill=tk.X, pady=10, padx=10)
        ttk.Label(pago_frame, text="Seleccione:").pack(side=tk.LEFT, padx=5)
        self.cbo_pago = ttk.Combobox(pago_frame, state="readonly", width=20)
        self.cbo_pago["values"] = ["efectivo", "tarjeta", "mercado_pago"]
        self.cbo_pago.current(0)
        self.cbo_pago.pack(side=tk.LEFT, padx=5)

        boton_frame = ttk.Frame(top, padding=10)
        boton_frame.pack(fill=tk.X, pady=10, padx=10)
        ttk.Button(boton_frame, text="Cancelar", command=top.destroy).pack(side=tk.RIGHT, padx=5)
        

        def pagar_y_cerrar():
         self._pagar()
         top.destroy()  

        ttk.Button(boton_frame, text="Pagar", command=pagar_y_cerrar).pack(side=tk.RIGHT, padx=5)

    def _pagar(self) -> None:
    
        if not self.carrito.items:
            messagebox.showinfo("Carrito vacío", "Agregue productos antes de pagar.")
            return
        
        medio = self.cbo_pago.get()
        if medio == "efectivo":
            fabrica_pago = FabricaPagoEfectivo()
        elif medio == "tarjeta":
            fabrica_pago = FabricaPagoTarjeta()
        elif medio == "mercado_pago":
            fabrica_pago = FabricaPagoMercadoPago()
        else:
            messagebox.showerror("Error", "Seleccione un medio de pago válido.")
            return
        
        procesador = fabrica_pago.crear_procesador()
        estrategia = FabricaDescuento.obtener(self.carrito.usuario.tipo)
        srv_prec = ServicioPrecios(estrategia)
        checkout = ServicioCheckout(self.inv)


        try:
            ok = checkout.confirmar(self.carrito, procesador, srv_prec)
            if ok:
                # --- Generar comprobante JSON ---
                total_bruto = self.carrito.total_bruto()
                total_neto = srv_prec.total_con_descuento(self.carrito)
                descuento = total_bruto - total_neto
                try:
                    ruta = comprobante.generar_comprobante_json(
                        cliente=self.carrito.usuario.nombre,
                        carrito=self.carrito,
                        total_bruto=total_bruto,
                        descuento=descuento,
                        total_neto=total_neto,
                        medio_pago=medio
                    )
                    messagebox.showinfo("Comprobante", f"Comprobante guardado en:\n{ruta}")
                except Exception as e:
                    messagebox.showwarning("Comprobante", f"No se pudo generar el comprobante: {e}")

                messagebox.showinfo("Compra confirmada", "¡Gracias por su compra!")
                self.carrito.vaciar()
                self._refrescar_carrito()
                self._refrescar_catalogo()
        except Exception as e:
            messagebox.showerror("No se pudo completar la compra", str(e))
            
        

    
    def editar_producto(self):
        sel = self.tree_cat.focus()
        if not sel:
            messagebox.showwarning("Selección requerida", "Seleccione un producto del catálogo para editar.")
            return
        pid = int(self.tree_cat.item(sel, "values")[0])
        try:
            producto = self.inv.obtener(pid)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo obtener el producto: {e}")
            return

        win = tk.Toplevel(self.root)
        win.title("Editar producto")
        win.transient(self.root)
        win.grab_set()

        frm = ttk.Frame(win, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text="ID:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        ent_id = ttk.Entry(frm, width=12)
        ent_id.grid(row=0, column=1, sticky="w", padx=4, pady=4)
        ent_id.insert(0, str(producto.id))
        ent_id.config(state="disabled")  # No permitir cambiar el ID

        ttk.Label(frm, text="Nombre:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        ent_nombre = ttk.Entry(frm, width=32)
        ent_nombre.grid(row=1, column=1, sticky="w", padx=4, pady=4)
        ent_nombre.insert(0, producto.nombre)

        ttk.Label(frm, text="Precio:").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        ent_precio = ttk.Entry(frm, width=12)
        ent_precio.grid(row=2, column=1, sticky="w", padx=4, pady=4)
        ent_precio.insert(0, str(producto.precio))

        ttk.Label(frm, text="Stock:").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        ent_stock = ttk.Entry(frm, width=12)
        ent_stock.grid(row=3, column=1, sticky="w", padx=4, pady=4)
        ent_stock.insert(0, str(producto.stock))

        btns = ttk.Frame(frm)
        btns.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(btns, text="Cancelar", command=win.destroy).pack(side=tk.RIGHT, padx=4)
        ttk.Button(btns, text="Guardar", command=lambda: on_guardar()).pack(side=tk.RIGHT, padx=4)

        def on_guardar():
            try:
                nombre = ent_nombre.get().strip()
                if not nombre:
                    raise ValueError("El nombre no puede estar vacío.")

                precio_txt = ent_precio.get().strip().replace(",", ".")
                precio = float(precio_txt)
                if precio < 0:
                    raise ValueError("El precio no puede ser negativo.")

                stock = int(ent_stock.get().strip())
                if stock < 0:
                    raise ValueError("El stock no puede ser negativo.")

                # Actualiza el producto
                producto.nombre = nombre
                producto.precio = precio
                producto.stock = stock

                self._refrescar_catalogo()
                messagebox.showinfo("Producto editado", "Los cambios se guardaron correctamente.")
                win.destroy()

            except ValueError as ve:
                messagebox.showerror("Datos inválidos", str(ve))
            except Exception as e:
                messagebox.showerror("Error", str(e))


    def eliminar_producto(self): #***NUEVO METODO***
        sel = self.tree_cat.focus()
        if not sel:
            messagebox.showwarning("Selección requerida", "Seleccione un producto del catálogo para eliminar.")
            return
        pid = int(self.tree_cat.item(sel, "values")[0])
        # Confirmar antes de eliminar
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este producto del catálogo?"):
            try:
                self.inv.eliminar(pid)  
                self._refrescar_catalogo()
                messagebox.showinfo("Eliminado", "Producto eliminado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")

    #Nuevo metodo 
    def _sugerir_id(self) -> int:
            ids = [p.id for p in self.inv.todos()]
            return max(ids) + 1 if ids else 1

    def _abrir_dialogo_nuevo_producto(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("Nuevo producto")
        win.transient(self.root)
        win.grab_set()
    
        # --- Formulario ---
        frm = ttk.Frame(win, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text="ID:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        ent_id = ttk.Entry(frm, width=12)
        ent_id.grid(row=0, column=1, sticky="w", padx=4, pady=4)
        ent_id.insert(0, str(self._sugerir_id()))

        ttk.Label(frm, text="Nombre:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        ent_nombre = ttk.Entry(frm, width=32)
        ent_nombre.grid(row=1, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(frm, text="Precio:").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        ent_precio = ttk.Entry(frm, width=12)
        ent_precio.grid(row=2, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(frm, text="Stock:").grid(row=3, column=0, sticky="e", padx=4, pady=4)
        ent_stock = ttk.Entry(frm, width=12)
        ent_stock.grid(row=3, column=1, sticky="w", padx=4, pady=4)

        # --- Botones ---
        btns = ttk.Frame(frm)
        btns.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(btns, text="Cancelar", command=win.destroy).pack(side=tk.RIGHT, padx=4)
        ttk.Button(btns, text="Guardar", command=lambda: on_guardar()).pack(side=tk.RIGHT, padx=4)

        # Validación y guardado
        def on_guardar():
            try:
                pid = int(ent_id.get().strip())
                nombre = ent_nombre.get().strip()
                if not nombre:
                    raise ValueError("El nombre no puede estar vacío.")

                # Acepta coma o punto decimal
                precio_txt = ent_precio.get().strip().replace(",", ".")
                precio = float(precio_txt)
                if precio < 0:
                    raise ValueError("El precio no puede ser negativo.")

                stock = int(ent_stock.get().strip())
                if stock < 0:
                    raise ValueError("El stock no puede ser negativo.")

                # Evitar sobrescribir si ya existe el ID
                try:
                    self.inv.obtener(pid)
                    messagebox.showerror("ID duplicado", f"Ya existe un producto con id {pid}.")
                    return
                except KeyError:
                    pass  # no existe, seguimos

                nuevo = Producto(pid, nombre, precio, stock)
                self.inv.registrar_producto(nuevo)
                self._refrescar_catalogo()
                messagebox.showinfo("Producto creado", f"Se agregó '{nombre}' (id {pid}).")
                win.destroy()

            except ValueError as ve:
                messagebox.showerror("Datos inválidos", str(ve))
            except Exception as e:
                messagebox.showerror("Error", str(e))
            
