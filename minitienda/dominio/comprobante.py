from __future__ import annotations
import json, os
from datetime import datetime
from ..dominio.carrito import Carrito

def generar_comprobante_json(
    cliente: str,
    carrito: Carrito,
    total_bruto: float,
    descuento: float,
    total_neto: float,
    medio_pago: str,
    dir_salida: str = "minitienda/servicios/tickes",
) -> str:
    items = [
        {
            "id": it.producto.id,
            "nombre": it.producto.nombre,
            "precio_unitario": it.producto.precio,
            "cantidad": it.cantidad,
            "subtotal": it.subtotal,
        }
        for it in carrito.items
    ]

    data = {
        "cliente": cliente,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "medio_pago": medio_pago,
        "totales": {
            "bruto": total_bruto,
            "descuento": descuento,
            "neto": total_neto,
        },
        "items": items,
    }

    os.makedirs(dir_salida, exist_ok=True)
    seguro = "".join(c for c in cliente if c.isalnum() or c in " _-").strip().replace(" ", "_")
    nombre = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{seguro or 'cliente'}.json"
    ruta = os.path.join(dir_salida, nombre)

    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return ruta  # devuelve la ruta del archivo creado
