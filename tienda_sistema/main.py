"""
╔══════════════════════════════════════════════════════════════╗
║         SISTEMA DE GESTIÓN DE TIENDA — main.py              ║
║  Punto de entrada principal de la aplicación.               ║
║  Inicializa la BD, construye la ventana raíz y lanza        ║
║  el bucle principal de Tkinter.                             ║
╚══════════════════════════════════════════════════════════════╝

Estructura del proyecto:
    tienda_sistema/
    ├── main.py                  ← ESTE ARCHIVO
    ├── database/
    │   ├── __init__.py
    │   └── db_config.py         ← GestorBaseDatos
    ├── models/
    │   ├── __init__.py
    │   ├── producto.py          ← Clase Producto
    │   └── cliente.py           ← Clase Cliente
    ├── views/
    │   ├── __init__.py
    │   ├── vista_productos.py   ← Módulo UI Productos
    │   └── vista_clientes.py    ← Módulo UI Clientes
    └── utils/
        ├── __init__.py
        └── ui_helpers.py        ← Estilos y widgets reutilizables

Requisitos:
    pip install mysql-connector-python
    MySQL corriendo en localhost (XAMPP / phpMyAdmin)
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox

# ── Imports del proyecto
from database.db_config import GestorBaseDatos
from views.vista_productos import VistaProductos
from views.vista_clientes import VistaClientes
from utils.ui_helpers import (
    COLOR, FONT, aplicar_estilo_global
)


# ══════════════════════════════════════════════
# VENTANA PRINCIPAL
# ══════════════════════════════════════════════

class AplicacionTienda(tk.Tk):
    """
    Clase principal de la aplicación.
    Hereda de tk.Tk para ser la ventana raíz.
    Gestiona el ciclo de vida y coordina los módulos.
    """

    TITULO   = "🏪  Sistema de Gestión — Tienda"
    GEOMETRY = "1200x720"
    MIN_SIZE = (900, 600)

    def __init__(self):
        """Constructor: inicializa la ventana y la base de datos."""
        super().__init__()
        self.title(self.TITULO)
        self.geometry(self.GEOMETRY)
        self.minsize(*self.MIN_SIZE)
        self.configure(bg=COLOR["bg_dark"])
        # self.iconphoto(False, self._icono_placeholder())

        # Aplicar estilos globales ttk
        aplicar_estilo_global(self)

        # Conectar a la base de datos
        self.db = self._iniciar_bd()
        if self.db is None:
            return  # Error fatal, la ventana se cerró

        # Construir la interfaz
        self._construir_ui()

        # Limpiar al cerrar
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

    # ──────────────────────────────────────────────
    # INICIALIZACIÓN BD
    # ──────────────────────────────────────────────

    def _iniciar_bd(self) -> GestorBaseDatos | None:
        """
        Intenta conectar con MySQL. Muestra un error amigable
        y cierra la app si no es posible.
        """
        try:
            return GestorBaseDatos()
        except ConnectionError as e:
            messagebox.showerror(
                "Error de conexión",
                f"{e}\n\n"
                "Verifica que:\n"
                "  • XAMPP / MySQL esté corriendo\n"
                "  • El usuario y contraseña en db_config.py sean correctos\n"
                "  • El puerto 3306 esté disponible"
            )
            self.destroy()
            return None

    # ──────────────────────────────────────────────
    # CONSTRUCCIÓN UI
    # ──────────────────────────────────────────────

    def _construir_ui(self):
        """Construye la interfaz principal con barra superior y pestañas."""
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        # Barra superior (título + estado BD)
        self._construir_barra_top()

        # Notebook principal con los módulos
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew",
                           padx=0, pady=0)

        # ── Módulo Productos
        self.vista_productos = VistaProductos(self.notebook, self.db)
        self.notebook.add(self.vista_productos,
                          text="  📦  Productos  ")

        # ── Módulo Clientes
        self.vista_clientes = VistaClientes(self.notebook, self.db)
        self.notebook.add(self.vista_clientes,
                          text="  👤  Clientes  ")

        # Barra de estado inferior
        self._construir_barra_estado()

    def _construir_barra_top(self):
        """Barra de título superior con logo e indicador de BD."""
        barra = tk.Frame(self, bg=COLOR["header_bg"],
                         pady=0, relief="flat")
        barra.grid(row=0, column=0, sticky="ew")
        barra.columnconfigure(1, weight=1)

        # Logo / Título
        tk.Label(barra,
                 text="🏪  SISTEMA DE GESTIÓN DE TIENDA",
                 font=("Segoe UI", 14, "bold"),
                 bg=COLOR["header_bg"],
                 fg=COLOR["accent"],
                 pady=14, padx=20).grid(row=0, column=0, sticky="w")

        # Indicador de conexión
        ind = tk.Label(barra,
                       text="●  Conectado a MySQL",
                       font=FONT["label_b"],
                       bg=COLOR["header_bg"],
                       fg=COLOR["success"],
                       padx=20)
        ind.grid(row=0, column=2, sticky="e")

    def _construir_barra_estado(self):
        """Barra inferior con información del sistema."""
        barra = tk.Frame(self, bg=COLOR["bg_dark"],
                         pady=4)
        barra.grid(row=2, column=0, sticky="ew")

        tk.Label(barra,
                 text="Base de datos: tienda_db  |  "
                      "Host: localhost:3306  |  "
                      "Desarrollado con Python + Tkinter + MySQL",
                 font=("Segoe UI", 8),
                 bg=COLOR["bg_dark"],
                 fg=COLOR["text_muted"],
                 padx=16).pack(side="left")

    # ──────────────────────────────────────────────
    # CICLO DE VIDA
    # ──────────────────────────────────────────────

    def _al_cerrar(self):
        """Limpia recursos al cerrar la aplicación."""
        if messagebox.askyesno("Salir",
                               "¿Deseas cerrar el sistema?"):
            if self.db:
                self.db.cerrar()
            self.destroy()

    def _icono_placeholder(self) -> tk.PhotoImage:
        """Genera un PhotoImage vacío como placeholder de ícono."""
        return tk.PhotoImage()


# ══════════════════════════════════════════════
# PUNTO DE ENTRADA
# ══════════════════════════════════════════════

if __name__ == "__main__":
    app = AplicacionTienda()
    app.mainloop()
