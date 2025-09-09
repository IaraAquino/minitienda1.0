from __future__ import annotations
from tkinter import messagebox
from .base import ProcesadorPago

class PagoMercadoPago(ProcesadorPago):
    def pagar(self, monto: float) -> bool:
        # Simulación simple
        messagebox.showinfo("Pago con Mercado Pago", f"Pago aprobado en Mercado Pago por ${monto:,.2f}")
        return True