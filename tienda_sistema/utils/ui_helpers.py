"""
Módulo: ui_helpers.py
Descripción: Constantes de estilo y widgets reutilizables para toda la UI.
"""

import tkinter as tk
from tkinter import ttk, messagebox

# ──────────────────────────────────────────────
# PALETA DE COLORES
# ──────────────────────────────────────────────
COLOR = {
    "bg_dark":      "#0F1923",
    "bg_panel":     "#16232E",
    "bg_card":      "#1E3044",
    "accent":       "#00D4AA",
    "accent2":      "#0099CC",
    "danger":       "#E84040",
    "warning":      "#F5A623",
    "success":      "#2ECC71",
    "text_light":   "#E8F4F8",
    "text_muted":   "#7A9EAF",
    "border":       "#2A4A5E",
    "header_bg":    "#0A1520",
    "row_even":     "#1A2D3E",
    "row_odd":      "#162535",
}

FONT = {
    "title":    ("Segoe UI", 20, "bold"),
    "subtitle": ("Segoe UI", 13, "bold"),
    "label":    ("Segoe UI", 10),
    "label_b":  ("Segoe UI", 10, "bold"),
    "entry":    ("Segoe UI", 10),
    "btn":      ("Segoe UI", 10, "bold"),
    "table":    ("Segoe UI", 9),
    "table_h":  ("Segoe UI", 9, "bold"),
    "mono":     ("Consolas", 10),
}


# ──────────────────────────────────────────────
# ESTILO GLOBAL TTK
# ──────────────────────────────────────────────

def aplicar_estilo_global(root: tk.Tk):
    """Configura el tema ttk oscuro para toda la aplicación."""
    style = ttk.Style(root)
    style.theme_use("clam")

    # Treeview (tabla)
    style.configure("Treeview",
                    background=COLOR["bg_card"],
                    foreground=COLOR["text_light"],
                    fieldbackground=COLOR["bg_card"],
                    rowheight=26,
                    font=FONT["table"],
                    borderwidth=0)
    style.configure("Treeview.Heading",
                    background=COLOR["header_bg"],
                    foreground=COLOR["accent"],
                    font=FONT["table_h"],
                    relief="flat")
    style.map("Treeview",
              background=[("selected", COLOR["accent2"])],
              foreground=[("selected", "#FFFFFF")])
    style.map("Treeview.Heading",
              background=[("active", COLOR["bg_dark"])])

    # Scrollbar
    style.configure("Vertical.TScrollbar",
                    background=COLOR["bg_panel"],
                    troughcolor=COLOR["bg_dark"],
                    arrowcolor=COLOR["text_muted"])

    # Notebook (pestañas)
    style.configure("TNotebook",
                    background=COLOR["bg_dark"],
                    borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=COLOR["bg_panel"],
                    foreground=COLOR["text_muted"],
                    padding=[16, 8],
                    font=FONT["label_b"])
    style.map("TNotebook.Tab",
              background=[("selected", COLOR["bg_card"])],
              foreground=[("selected", COLOR["accent"])])

    # Separador
    style.configure("TSeparator", background=COLOR["border"])


# ──────────────────────────────────────────────
# WIDGETS REUTILIZABLES
# ──────────────────────────────────────────────

def make_button(parent, text: str, command, color: str = "accent",
                width: int = 14) -> tk.Button:
    """Crea un botón estilizado."""
    bg = COLOR.get(color, COLOR["accent"])
    fg = COLOR["bg_dark"] if color in ("accent", "warning", "success") else "#FFFFFF"
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
        font=FONT["btn"], relief="flat", cursor="hand2",
        padx=10, pady=6, width=width
    )
    # Hover effect
    btn.bind("<Enter>", lambda e: btn.config(bg=_lighten(bg)))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def make_label(parent, text: str, style: str = "label",
               color: str = "text_light") -> tk.Label:
    """Crea una etiqueta con el estilo del sistema."""
    return tk.Label(parent, text=text,
                    font=FONT.get(style, FONT["label"]),
                    bg=COLOR["bg_card"],
                    fg=COLOR.get(color, COLOR["text_light"]))


def make_entry(parent, textvariable=None, width: int = 30) -> tk.Entry:
    """Crea un campo de texto estilizado."""
    return tk.Entry(parent,
                    textvariable=textvariable,
                    font=FONT["entry"],
                    bg=COLOR["bg_dark"],
                    fg=COLOR["text_light"],
                    insertbackground=COLOR["accent"],
                    relief="flat",
                    highlightthickness=1,
                    highlightbackground=COLOR["border"],
                    highlightcolor=COLOR["accent"],
                    width=width)


def make_table(parent, columnas: list[str], anchos: list[int]) -> ttk.Treeview:
    """Crea y configura un Treeview con columnas dadas."""
    tree = ttk.Treeview(parent, columns=columnas, show="headings",
                        selectmode="browse")
    for col, ancho in zip(columnas, anchos):
        tree.heading(col, text=col)
        tree.column(col, width=ancho, minwidth=40, anchor="center")
    tree.tag_configure("even", background=COLOR["row_even"])
    tree.tag_configure("odd",  background=COLOR["row_odd"])
    return tree


def add_scrollbar(parent, widget) -> ttk.Scrollbar:
    """Agrega scrollbar vertical a un widget y lo configura."""
    sb = ttk.Scrollbar(parent, orient="vertical", command=widget.yview)
    widget.configure(yscrollcommand=sb.set)
    return sb


def fill_table(tree: ttk.Treeview, filas: list[list]):
    """Limpia y rellena el Treeview con las filas dadas."""
    tree.delete(*tree.get_children())
    for i, fila in enumerate(filas):
        tag = "even" if i % 2 == 0 else "odd"
        tree.insert("", "end", values=fila, tags=(tag,))


def mostrar_error(msg: str):
    messagebox.showerror("Error", msg)


def mostrar_info(msg: str):
    messagebox.showinfo("Información", msg)


def confirmar(msg: str) -> bool:
    return messagebox.askyesno("Confirmar", msg)


def _lighten(hex_color: str) -> str:
    """Aclara un color hex en ~20 puntos."""
    try:
        r = min(255, int(hex_color[1:3], 16) + 20)
        g = min(255, int(hex_color[3:5], 16) + 20)
        b = min(255, int(hex_color[5:7], 16) + 20)
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return hex_color
