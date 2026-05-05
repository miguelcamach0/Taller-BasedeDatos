"""
Módulo: vista_clientes.py
Descripción: Interfaz gráfica Tkinter para la gestión de Clientes
             (CRUD + Historial de Compras + Informes).
"""

import tkinter as tk
from tkinter import ttk

from database.db_config import GestorBaseDatos
from models.cliente import Cliente
from utils.ui_helpers import (
    COLOR, FONT, make_button, make_label, make_entry,
    make_table, add_scrollbar, fill_table,
    mostrar_error, mostrar_info, confirmar
)


class VistaClientes(tk.Frame):
    """
    Módulo de interfaz para gestión de Clientes.
    Hereda de tk.Frame para embeberse en el contenedor principal.
    """

    COL_CLI  = ["ID", "Nombre", "Apellidos", "Email"]
    ANC_CLI  = [50, 140, 160, 200]
    COL_HIST = ["ID Compra", "Monto ($)", "Descripción", "Fecha"]
    ANC_HIST = [80, 110, 200, 160]

    def __init__(self, parent, db: GestorBaseDatos):
        """Constructor: recibe contenedor padre y conexión a BD."""
        super().__init__(parent, bg=COLOR["bg_dark"])
        self.db = db
        self._cliente_sel_id = None

        self._construir_ui()
        self.actualizar_tabla_clientes()

    # ──────────────────────────────────────────────
    # CONSTRUCCIÓN DE LA UI
    # ──────────────────────────────────────────────

    def _construir_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Encabezado
        hdr = tk.Frame(self, bg=COLOR["header_bg"], pady=12)
        hdr.grid(row=0, column=0, sticky="ew")
        tk.Label(hdr, text="👤  Gestión de Clientes",
                 font=FONT["title"], bg=COLOR["header_bg"],
                 fg=COLOR["accent2"]).pack(side="left", padx=20)

        # Cuerpo
        body = tk.Frame(self, bg=COLOR["bg_dark"])
        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=3)
        body.rowconfigure(1, weight=2)

        self._construir_formulario(body)
        self._construir_tabla_clientes(body)
        self._construir_historial(body)

        # Barra de informes
        self._construir_barra_informes()

    def _construir_formulario(self, parent):
        """Panel izquierdo: formulario CRUD del cliente."""
        form = tk.Frame(parent, bg=COLOR["bg_card"],
                        padx=18, pady=18)
        form.grid(row=0, column=0, rowspan=2, sticky="ns", padx=(0, 10))

        tk.Label(form, text="Datos del Cliente",
                 font=FONT["subtitle"], bg=COLOR["bg_card"],
                 fg=COLOR["accent2"]).grid(row=0, column=0, columnspan=2,
                                            pady=(0, 14), sticky="w")

        campos = [("Nombre:", "nombre"), ("Apellidos:", "apellidos"),
                  ("Email:", "email")]
        self._vars = {}
        for i, (lbl, key) in enumerate(campos, start=1):
            tk.Label(form, text=lbl, font=FONT["label_b"],
                     bg=COLOR["bg_card"],
                     fg=COLOR["text_muted"]).grid(row=i, column=0,
                                                   sticky="w", pady=5)
            var = tk.StringVar()
            self._vars[key] = var
            make_entry(form, textvariable=var, width=22).grid(
                row=i, column=1, pady=5, padx=(8, 0))

        # Botones CRUD
        sep = tk.Frame(form, bg=COLOR["border"], height=1)
        sep.grid(row=len(campos)+1, column=0, columnspan=2,
                 sticky="ew", pady=12)

        base = len(campos) + 2
        btns = [
            ("➕  Nuevo",     self._nuevo,    "accent"),
            ("💾  Guardar",   self._guardar,  "accent2"),
            ("✏️  Editar",    self._cargar,   "warning"),
            ("🗑️  Eliminar", self._eliminar, "danger"),
        ]
        for j, (txt, cmd, col) in enumerate(btns):
            make_button(form, txt, cmd, color=col, width=18).grid(
                row=base + j, column=0, columnspan=2, pady=4, sticky="ew")

        # Sección historial de compras
        sep2 = tk.Frame(form, bg=COLOR["border"], height=1)
        sep2.grid(row=base+len(btns), column=0, columnspan=2,
                  sticky="ew", pady=12)

        tk.Label(form, text="Registrar Compra",
                 font=FONT["subtitle"], bg=COLOR["bg_card"],
                 fg=COLOR["accent"]).grid(row=base+len(btns)+1,
                                          column=0, columnspan=2,
                                          sticky="w", pady=(0, 8))

        tk.Label(form, text="Monto ($):", font=FONT["label_b"],
                 bg=COLOR["bg_card"],
                 fg=COLOR["text_muted"]).grid(row=base+len(btns)+2,
                                              column=0, sticky="w")
        self._var_monto = tk.StringVar()
        make_entry(form, textvariable=self._var_monto,
                   width=22).grid(row=base+len(btns)+2,
                                  column=1, padx=(8, 0), pady=3)

        tk.Label(form, text="Descripción:", font=FONT["label_b"],
                 bg=COLOR["bg_card"],
                 fg=COLOR["text_muted"]).grid(row=base+len(btns)+3,
                                              column=0, sticky="w")
        self._var_desc = tk.StringVar()
        make_entry(form, textvariable=self._var_desc,
                   width=22).grid(row=base+len(btns)+3,
                                  column=1, padx=(8, 0), pady=3)

        make_button(form, "💳  Agregar Compra",
                    self._agregar_compra,
                    color="success", width=18).grid(
                        row=base+len(btns)+4, column=0, columnspan=2,
                        pady=(8, 2), sticky="ew")

        make_button(form, "🗑️ Quitar Compra",
                    self._quitar_compra,
                    color="danger", width=18).grid(
                        row=base+len(btns)+5, column=0, columnspan=2,
                        pady=2, sticky="ew")

        # Búsqueda
        sep3 = tk.Frame(form, bg=COLOR["border"], height=1)
        sep3.grid(row=base+len(btns)+6, column=0, columnspan=2,
                  sticky="ew", pady=10)
        tk.Label(form, text="🔍 Buscar:", font=FONT["label_b"],
                 bg=COLOR["bg_card"],
                 fg=COLOR["text_muted"]).grid(row=base+len(btns)+7,
                                              column=0, sticky="w")
        self._var_buscar = tk.StringVar()
        self._var_buscar.trace_add("write", lambda *_: self._buscar())
        make_entry(form, textvariable=self._var_buscar,
                   width=22).grid(row=base+len(btns)+7,
                                  column=1, padx=(8, 0))

    def _construir_tabla_clientes(self, parent):
        """Tabla principal de clientes."""
        lbl_frame = tk.Frame(parent, bg=COLOR["bg_dark"])
        lbl_frame.grid(row=0, column=1, sticky="nsew")
        lbl_frame.columnconfigure(0, weight=1)
        lbl_frame.rowconfigure(1, weight=1)

        tk.Label(lbl_frame, text="Lista de Clientes",
                 font=FONT["subtitle"], bg=COLOR["bg_dark"],
                 fg=COLOR["text_muted"]).grid(row=0, column=0,
                                              sticky="w", pady=(0, 4))

        inner = tk.Frame(lbl_frame, bg=COLOR["bg_dark"])
        inner.grid(row=1, column=0, sticky="nsew")
        inner.columnconfigure(0, weight=1)
        inner.rowconfigure(0, weight=1)

        self.tabla_cli = make_table(inner, self.COL_CLI, self.ANC_CLI)
        self.tabla_cli.grid(row=0, column=0, sticky="nsew")
        self.tabla_cli.bind("<<TreeviewSelect>>", self._on_select_cliente)

        sb = add_scrollbar(inner, self.tabla_cli)
        sb.grid(row=0, column=1, sticky="ns")

    def _construir_historial(self, parent):
        """Panel inferior: historial de compras del cliente seleccionado."""
        panel = tk.Frame(parent, bg=COLOR["bg_panel"], pady=8)
        panel.grid(row=1, column=1, sticky="nsew", pady=(10, 0))
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        self._lbl_historial = tk.Label(
            panel, text="Historial de Compras — selecciona un cliente",
            font=FONT["subtitle"], bg=COLOR["bg_panel"],
            fg=COLOR["text_muted"])
        self._lbl_historial.grid(row=0, column=0, sticky="w",
                                  padx=10, pady=(0, 4))

        inner = tk.Frame(panel, bg=COLOR["bg_panel"])
        inner.grid(row=1, column=0, sticky="nsew", padx=8)
        inner.columnconfigure(0, weight=1)
        inner.rowconfigure(0, weight=1)

        self.tabla_hist = make_table(inner, self.COL_HIST, self.ANC_HIST)
        self.tabla_hist.grid(row=0, column=0, sticky="nsew")
        sb2 = add_scrollbar(inner, self.tabla_hist)
        sb2.grid(row=0, column=1, sticky="ns")

    def _construir_barra_informes(self):
        """Barra inferior con botones de informes."""
        barra = tk.Frame(self, bg=COLOR["bg_panel"], pady=10)
        barra.grid(row=2, column=0, sticky="ew")

        tk.Label(barra, text="📊 INFORMES:",
                 font=FONT["label_b"], bg=COLOR["bg_panel"],
                 fg=COLOR["text_muted"]).pack(side="left", padx=(16, 8))

        informes = [
            ("👤 Total por Cliente",   self._inf_total_cliente),
            ("💵 Total de Compras",    self._inf_total_global),
        ]
        for txt, cmd in informes:
            make_button(barra, txt, cmd, color="accent2", width=22).pack(
                side="left", padx=6)

    # ──────────────────────────────────────────────
    # CRUD HANDLERS — CLIENTES
    # ──────────────────────────────────────────────

    def _nuevo(self):
        self._cliente_sel_id = None
        for var in self._vars.values():
            var.set("")

    def _guardar(self):
        nombre    = self._vars["nombre"].get().strip()
        apellidos = self._vars["apellidos"].get().strip()
        email     = self._vars["email"].get().strip()

        if not all([nombre, apellidos, email]):
            mostrar_error("Todos los campos son obligatorios.")
            return

        if self._cliente_sel_id:
            c = Cliente(self.db, id=self._cliente_sel_id,
                        nombre=nombre, apellidos=apellidos, email=email)
            try:
                c.actualizar()
                mostrar_info("Cliente actualizado.")
            except Exception as e:
                mostrar_error(str(e))
                return
        else:
            c = Cliente(self.db, nombre=nombre,
                        apellidos=apellidos, email=email)
            try:
                c.guardar()
                mostrar_info(f"Cliente '{nombre}' registrado con ID {c.id}.")
            except Exception as e:
                mostrar_error(str(e))
                return

        self._nuevo()
        self.actualizar_tabla_clientes()

    def _cargar(self):
        sel = self.tabla_cli.selection()
        if not sel:
            mostrar_error("Selecciona un cliente de la tabla.")
            return
        v = self.tabla_cli.item(sel[0])["values"]
        self._cliente_sel_id = v[0]
        self._vars["nombre"].set(v[1])
        self._vars["apellidos"].set(v[2])
        self._vars["email"].set(v[3])

    def _eliminar(self):
        sel = self.tabla_cli.selection()
        if not sel:
            mostrar_error("Selecciona un cliente de la tabla.")
            return
        v = self.tabla_cli.item(sel[0])["values"]
        if confirmar(f"¿Eliminar a '{v[1]} {v[2]}' y todo su historial?"):
            Cliente(self.db, id=v[0]).eliminar()
            mostrar_info("Cliente eliminado.")
            self._nuevo()
            fill_table(self.tabla_hist, [])
            self.actualizar_tabla_clientes()

    def _on_select_cliente(self, event):
        sel = self.tabla_cli.selection()
        if not sel:
            return
        v = self.tabla_cli.item(sel[0])["values"]
        self._cliente_sel_id = v[0]
        self._lbl_historial.config(
            text=f"Historial — {v[1]} {v[2]}")
        self._cargar_historial(v[0])

    # ──────────────────────────────────────────────
    # HISTORIAL
    # ──────────────────────────────────────────────

    def _cargar_historial(self, cliente_id: int):
        c = Cliente(self.db, id=cliente_id)
        hist = c.obtener_historial()
        filas = [(h["id"], f"{float(h['monto']):,.2f}",
                  h["descripcion"] or "—",
                  str(h["fecha"])) for h in hist]
        fill_table(self.tabla_hist, filas)

    def _agregar_compra(self):
        if not self._cliente_sel_id:
            mostrar_error("Selecciona un cliente primero.")
            return
        monto_s = self._var_monto.get().strip()
        desc    = self._var_desc.get().strip()
        if not monto_s:
            mostrar_error("Ingresa el monto de la compra.")
            return
        try:
            monto = float(monto_s)
        except ValueError:
            mostrar_error("El monto debe ser un valor numérico.")
            return
        c = Cliente(self.db, id=self._cliente_sel_id)
        c.agregar_compra(monto, desc)
        mostrar_info(f"Compra de ${monto:,.2f} registrada.")
        self._var_monto.set("")
        self._var_desc.set("")
        self._cargar_historial(self._cliente_sel_id)

    def _quitar_compra(self):
        sel = self.tabla_hist.selection()
        if not sel:
            mostrar_error("Selecciona una compra del historial.")
            return
        v = self.tabla_hist.item(sel[0])["values"]
        compra_id = v[0]
        if confirmar(f"¿Eliminar la compra #{compra_id}?"):
            c = Cliente(self.db, id=self._cliente_sel_id)
            c.eliminar_compra(compra_id)
            mostrar_info("Compra eliminada.")
            self._cargar_historial(self._cliente_sel_id)

    # ──────────────────────────────────────────────
    # TABLA CLIENTES
    # ──────────────────────────────────────────────

    def actualizar_tabla_clientes(self):
        clientes = Cliente.obtener_todos(self.db)
        filas = [(c["id"], c["nombre"], c["apellidos"], c["email"])
                 for c in clientes]
        fill_table(self.tabla_cli, filas)

    def _buscar(self):
        termino = self._var_buscar.get().strip()
        if termino:
            clientes = Cliente.buscar(self.db, termino)
        else:
            clientes = Cliente.obtener_todos(self.db)
        filas = [(c["id"], c["nombre"], c["apellidos"], c["email"])
                 for c in clientes]
        fill_table(self.tabla_cli, filas)

    # ──────────────────────────────────────────────
    # INFORMES
    # ──────────────────────────────────────────────

    def _inf_total_cliente(self):
        datos = Cliente.informe_total_por_cliente(self.db)
        filas = [[f"{d['nombre']} {d['apellidos']}",
                  d["email"],
                  d["num_compras"],
                  f"${float(d['total_compras']):,.2f}"]
                 for d in datos]
        _VentanaInforme(self,
                        "👤 Total de Compras por Cliente",
                        [["Cliente", "Email",
                          "# Compras", "Total"]] + filas)

    def _inf_total_global(self):
        total = Cliente.valor_total_compras(self.db)
        _VentanaInforme(self,
                        "💵 Valor Total de Compras Realizadas",
                        [["Total global de todas las compras"],
                         [f"${total:,.2f}"]])


# ──────────────────────────────────────────────
# VENTANA AUXILIAR DE INFORME
# ──────────────────────────────────────────────

class _VentanaInforme(tk.Toplevel):
    """Ventana emergente genérica para informes."""

    def __init__(self, parent, titulo: str, datos: list[list]):
        super().__init__(parent)
        self.title(titulo)
        self.configure(bg=COLOR["bg_dark"])
        self.resizable(True, True)
        self.minsize(500, 300)

        tk.Label(self, text=titulo, font=FONT["subtitle"],
                 bg=COLOR["bg_dark"],
                 fg=COLOR["accent2"]).pack(pady=(14, 6), padx=16, anchor="w")

        frame = tk.Frame(self, bg=COLOR["bg_dark"])
        frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        if len(datos) < 2:
            tk.Label(frame, text="Sin datos disponibles.",
                     font=FONT["label"], bg=COLOR["bg_dark"],
                     fg=COLOR["text_muted"]).pack(pady=20)
            return

        encabezados = datos[0]
        filas       = datos[1:]
        anchos      = [max(130, len(str(c)) * 11) for c in encabezados]

        tree = make_table(frame, encabezados, anchos)
        tree.pack(side="left", fill="both", expand=True)
        sb = add_scrollbar(frame, tree)
        sb.pack(side="right", fill="y")
        fill_table(tree, filas)

        make_button(self, "✖  Cerrar", self.destroy,
                    color="danger", width=12).pack(pady=8)
