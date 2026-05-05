"""
Módulo: vista_productos.py
Descripción: Interfaz gráfica Tkinter para la gestión de Productos (CRUD + Informes).
"""

import tkinter as tk
from tkinter import ttk, simpledialog

from database.db_config import GestorBaseDatos
from models.producto import Producto
from utils.ui_helpers import (
    COLOR, FONT, make_button, make_label, make_entry,
    make_table, add_scrollbar, fill_table,
    mostrar_error, mostrar_info, confirmar
)


class VistaProductos(tk.Frame):
    """
    Módulo de interfaz para gestión de Productos.
    Hereda de tk.Frame para poder embeberse en un contenedor.
    """

    COLUMNAS = ["ID", "Nombre", "Precio ($)", "Stock", "Categoría"]
    ANCHOS   = [50, 200, 100, 80, 150]

    def __init__(self, parent, db: GestorBaseDatos):
        """Constructor: recibe el contenedor padre y la conexión a BD."""
        super().__init__(parent, bg=COLOR["bg_dark"])
        self.db = db
        self._producto_sel = None   # ID del producto seleccionado en tabla

        self._construir_ui()
        self.actualizar_tabla()

    # ──────────────────────────────────────────────
    # CONSTRUCCIÓN DE LA UI
    # ──────────────────────────────────────────────

    def _construir_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ── Encabezado
        hdr = tk.Frame(self, bg=COLOR["header_bg"], pady=12)
        hdr.grid(row=0, column=0, sticky="ew")
        tk.Label(hdr, text="📦  Gestión de Productos",
                 font=FONT["title"], bg=COLOR["header_bg"],
                 fg=COLOR["accent"]).pack(side="left", padx=20)

        # ── Cuerpo principal (formulario + tabla)
        body = tk.Frame(self, bg=COLOR["bg_dark"])
        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._construir_formulario(body)
        self._construir_tabla(body)

        # ── Barra de informes
        self._construir_barra_informes()

    def _construir_formulario(self, parent):
        """Panel izquierdo con campos del formulario y botones CRUD."""
        form = tk.Frame(parent, bg=COLOR["bg_card"],
                        relief="flat", bd=0, padx=18, pady=18)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        tk.Label(form, text="Datos del Producto",
                 font=FONT["subtitle"], bg=COLOR["bg_card"],
                 fg=COLOR["accent"]).grid(row=0, column=0, columnspan=2,
                                           pady=(0, 14), sticky="w")

        campos = [("Nombre:", "nombre"), ("Precio ($):", "precio"),
                  ("Stock:", "stock"), ("Categoría:", "categoria")]

        self._vars = {}
        for i, (label, key) in enumerate(campos, start=1):
            tk.Label(form, text=label, font=FONT["label_b"],
                     bg=COLOR["bg_card"],
                     fg=COLOR["text_muted"]).grid(row=i, column=0,
                                                   sticky="w", pady=5)
            var = tk.StringVar()
            self._vars[key] = var
            make_entry(form, textvariable=var,
                       width=22).grid(row=i, column=1, pady=5, padx=(8, 0))

        # Separador visual
        sep = tk.Frame(form, bg=COLOR["border"], height=1)
        sep.grid(row=len(campos)+1, column=0, columnspan=2,
                 sticky="ew", pady=14)

        # Botones CRUD
        btn_row = len(campos) + 2
        btns = [
            ("➕  Nuevo",      self._nuevo,     "accent"),
            ("💾  Guardar",    self._guardar,   "accent2"),
            ("✏️  Editar",     self._cargar,    "warning"),
            ("🗑️  Eliminar",  self._eliminar,  "danger"),
            ("🔄  Actualizar", self.actualizar_tabla, "bg_panel"),
        ]
        for j, (txt, cmd, col) in enumerate(btns):
            make_button(form, txt, cmd, color=col, width=18).grid(
                row=btn_row + j, column=0, columnspan=2,
                pady=4, sticky="ew")

        # Campo búsqueda
        sep2 = tk.Frame(form, bg=COLOR["border"], height=1)
        sep2.grid(row=btn_row+len(btns), column=0, columnspan=2,
                  sticky="ew", pady=12)

        tk.Label(form, text="🔍 Buscar:", font=FONT["label_b"],
                 bg=COLOR["bg_card"],
                 fg=COLOR["text_muted"]).grid(
                     row=btn_row+len(btns)+1, column=0, sticky="w")
        self._var_buscar = tk.StringVar()
        self._var_buscar.trace_add("write", lambda *_: self._buscar())
        make_entry(form, textvariable=self._var_buscar,
                   width=22).grid(row=btn_row+len(btns)+1,
                                  column=1, padx=(8, 0))

    def _construir_tabla(self, parent):
        """Panel derecho con la tabla de productos."""
        panel = tk.Frame(parent, bg=COLOR["bg_dark"])
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)

        self.tabla = make_table(panel, self.COLUMNAS, self.ANCHOS)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        self.tabla.bind("<<TreeviewSelect>>", self._on_select)

        sb = add_scrollbar(panel, self.tabla)
        sb.grid(row=0, column=1, sticky="ns")

    def _construir_barra_informes(self):
        """Barra inferior con botones de informes."""
        barra = tk.Frame(self, bg=COLOR["bg_panel"], pady=10)
        barra.grid(row=2, column=0, sticky="ew")

        tk.Label(barra, text="📊 INFORMES:",
                 font=FONT["label_b"],
                 bg=COLOR["bg_panel"],
                 fg=COLOR["text_muted"]).pack(side="left", padx=(16, 8))

        informes = [
            ("💰 Valor Total Inventario",   self._inf_valor_total),
            ("🏷️ Valor por Categoría",      self._inf_por_categoria),
            ("⚠️ Stock Bajo",               self._inf_stock_bajo),
        ]
        for txt, cmd in informes:
            make_button(barra, txt, cmd, color="accent", width=22).pack(
                side="left", padx=6)

    # ──────────────────────────────────────────────
    # CRUD HANDLERS
    # ──────────────────────────────────────────────

    def _nuevo(self):
        """Limpia el formulario para ingresar un nuevo producto."""
        self._producto_sel = None
        for var in self._vars.values():
            var.set("")

    def _guardar(self):
        """Guarda un nuevo producto o actualiza el seleccionado."""
        nombre    = self._vars["nombre"].get().strip()
        precio_s  = self._vars["precio"].get().strip()
        stock_s   = self._vars["stock"].get().strip()
        categoria = self._vars["categoria"].get().strip()

        if not all([nombre, precio_s, stock_s, categoria]):
            mostrar_error("Todos los campos son obligatorios.")
            return
        try:
            precio = float(precio_s)
            stock  = int(stock_s)
        except ValueError:
            mostrar_error("Precio debe ser numérico y Stock debe ser entero.")
            return

        if self._producto_sel:
            # Actualizar
            p = Producto(self.db, id=self._producto_sel,
                         nombre=nombre, precio=precio,
                         stock=stock, categoria=categoria)
            p.actualizar()
            mostrar_info("Producto actualizado correctamente.")
        else:
            # Insertar
            p = Producto(self.db, nombre=nombre, precio=precio,
                         stock=stock, categoria=categoria)
            p.guardar()
            mostrar_info(f"Producto '{nombre}' agregado con ID {p.id}.")

        self._nuevo()
        self.actualizar_tabla()

    def _cargar(self):
        """Carga el producto seleccionado en el formulario para editar."""
        sel = self.tabla.selection()
        if not sel:
            mostrar_error("Selecciona un producto de la tabla primero.")
            return
        valores = self.tabla.item(sel[0])["values"]
        self._producto_sel = valores[0]
        self._vars["nombre"].set(valores[1])
        self._vars["precio"].set(str(valores[2]).replace("$", "").strip())
        self._vars["stock"].set(valores[3])
        self._vars["categoria"].set(valores[4])

    def _eliminar(self):
        """Elimina el producto seleccionado de la BD."""
        sel = self.tabla.selection()
        if not sel:
            mostrar_error("Selecciona un producto de la tabla primero.")
            return
        valores = self.tabla.item(sel[0])["values"]
        pid, nombre = valores[0], valores[1]
        if confirmar(f"¿Eliminar el producto '{nombre}' (ID {pid})?"):
            Producto(self.db, id=pid).eliminar()
            mostrar_info("Producto eliminado.")
            self._nuevo()
            self.actualizar_tabla()

    def _on_select(self, event):
        sel = self.tabla.selection()
        if sel:
            self._producto_sel = self.tabla.item(sel[0])["values"][0]

    # ──────────────────────────────────────────────
    # TABLA
    # ──────────────────────────────────────────────

    def actualizar_tabla(self):
        """Recarga todos los productos desde la BD en la tabla."""
        productos = Producto.obtener_todos(self.db)
        filas = [(p["id"], p["nombre"], f"{p['precio']:.2f}",
                  p["stock"], p["categoria"]) for p in productos]
        fill_table(self.tabla, filas)

    def _buscar(self):
        termino = self._var_buscar.get().strip()
        if termino:
            productos = Producto.buscar(self.db, termino)
        else:
            productos = Producto.obtener_todos(self.db)
        filas = [(p["id"], p["nombre"], f"{p['precio']:.2f}",
                  p["stock"], p["categoria"]) for p in productos]
        fill_table(self.tabla, filas)

    # ──────────────────────────────────────────────
    # INFORMES
    # ──────────────────────────────────────────────

    def _inf_valor_total(self):
        """Muestra el valor total del inventario."""
        total = Producto.valor_total_inventario(self.db)
        _VentanaInforme(self, "💰 Valor Total del Inventario",
                        [["Valor total del inventario"],
                         [f"${total:,.2f}"]])

    def _inf_por_categoria(self):
        """Muestra el valor del inventario por categoría."""
        datos = Producto.valor_por_categoria(self.db)
        filas = [[d["categoria"], d["cantidad_productos"],
                  f"${float(d['valor_total']):,.2f}"]
                 for d in datos]
        _VentanaInforme(self, "🏷️ Valor por Categoría",
                        [["Categoría", "# Productos", "Valor Total"]] + filas)

    def _inf_stock_bajo(self):
        """Muestra productos con stock bajo (≤ 5 unidades)."""
        limite = simpledialog.askinteger(
            "Stock Bajo", "Mostrar productos con stock ≤ a:",
            initialvalue=5, minvalue=0, parent=self)
        if limite is None:
            return
        datos = Producto.productos_stock_bajo(self.db, limite)
        filas = [[d["id"], d["nombre"], d["stock"], d["categoria"]]
                 for d in datos]
        _VentanaInforme(
            self,
            f"⚠️ Productos con Stock ≤ {limite}  "
            f"({len(filas)} encontrados)",
            [["ID", "Nombre", "Stock", "Categoría"]] + filas
        )


# ──────────────────────────────────────────────
# VENTANA AUXILIAR DE INFORME
# ──────────────────────────────────────────────

class _VentanaInforme(tk.Toplevel):
    """Ventana emergente para mostrar resultados de informes en tabla."""

    def __init__(self, parent, titulo: str, datos: list[list]):
        super().__init__(parent)
        self.title(titulo)
        self.configure(bg=COLOR["bg_dark"])
        self.resizable(True, True)
        self.minsize(460, 300)

        tk.Label(self, text=titulo, font=FONT["subtitle"],
                 bg=COLOR["bg_dark"],
                 fg=COLOR["accent"]).pack(pady=(14, 6), padx=16, anchor="w")

        frame = tk.Frame(self, bg=COLOR["bg_dark"])
        frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        if len(datos) < 2:
            tk.Label(frame, text="Sin datos.", font=FONT["label"],
                     bg=COLOR["bg_dark"],
                     fg=COLOR["text_muted"]).pack(pady=20)
            return

        encabezados = datos[0]
        filas = datos[1:]
        anchos = [max(120, len(str(c)) * 11) for c in encabezados]

        tree = make_table(frame, encabezados, anchos)
        tree.pack(side="left", fill="both", expand=True)
        sb = add_scrollbar(frame, tree)
        sb.pack(side="right", fill="y")
        fill_table(tree, filas)

        make_button(self, "✖  Cerrar", self.destroy,
                    color="danger", width=12).pack(pady=8)
