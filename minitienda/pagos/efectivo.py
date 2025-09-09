from __future__ import annotations
from tkinter import messagebox
from .base import ProcesadorPago


class PagoEfectivo(ProcesadorPago):
    def pagar(self, monto: float) -> bool:
        messagebox.showinfo("Pago en efectivo", f"Abonado: ${monto:,.2f}")
        return True