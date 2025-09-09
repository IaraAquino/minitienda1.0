from __future__ import annotations
from tkinter import messagebox
from .base import ProcesadorPago


class PagoTarjeta(ProcesadorPago):
    def pagar(self, monto: float) -> bool:
        messagebox.showinfo("Pago con tarjeta", f"Autorización aprobada por ${monto:,.2f}")
        return True