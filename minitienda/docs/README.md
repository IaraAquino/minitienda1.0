# MiniTienda

MiniTienda es una aplicación de escritorio en Python para la gestión de una tienda simple, con soporte para usuarios, administración de productos, carrito de compras, descuentos y generación de comprobantes.

## Características

- Registro y login de usuarios (normal, estudiante, VIP, admin)
- Catálogo de productos con stock
- Carrito de compras
- Descuentos según tipo de usuario
- ABM de productos (solo admin)
- Alertas de stock bajo
- Generación de comprobantes en formato JSON

## Ejecución

1. Clona el repositorio:
   ```
   git clone https://github.com/IaraAquino/minitienda1.0.git
   ```
2. Ejecuta la aplicación:
   ```
   python -m minitienda.main
   ```

## Estructura del proyecto

- `minitienda/ui/` - Interfaz gráfica (Tkinter)
- `minitienda/dominio/` - Lógica de negocio (usuarios, productos, carrito, comprobante)
- `minitienda/observadores/` - Observadores de stock
- `minitienda/repositorios/` - Repositorios de datos
- `minitienda/datos/` - Datos de demo
- `minitienda/descuentos/` - Patrón y estrategias de descuento
- `minitienda/servicios/` - Checkout, precios y carpeta de comprobantes

## Uso

- Inicia sesión como admin (`admin` / `1234`) para acceder a la administración de productos.
- Los usuarios normales pueden comprar productos y ver su carrito.
- Los comprobantes se guardan en la carpeta `minitienda/tickes`.

## Autores y roles
- Aquino Iara - Jefe de proyecto
- Moroni Melanie, Moreno Agustina, Miglio Matías - Nuevo método de pago y vistas
- Vega Nestor, Cristini Pablo, Giarrocco Ignacio, Wehren Juan - ABM producto y comprobantes
- Ferreyra Fernando, Estefania Joaquin, Ginés Garrigó Franco - ABM usuario y administrador