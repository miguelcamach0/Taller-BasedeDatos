"""
Módulo: producto.py
Descripción: Clase Producto con sus operaciones CRUD y métodos de informe.
"""

from database.db_config import GestorBaseDatos


class Producto:
    """
    Representa un producto de la tienda y encapsula
    todas las operaciones sobre la tabla `productos`.
    """

    def __init__(self, db: GestorBaseDatos,
                 id: int = None, nombre: str = "",
                 precio: float = 0.0, stock: int = 0,
                 categoria: str = ""):
        """
        Constructor del producto.

        Args:
            db       : Instancia activa de GestorBaseDatos.
            id       : Identificador único (None para nuevos).
            nombre   : Nombre del producto.
            precio   : Precio unitario.
            stock    : Unidades disponibles.
            categoria: Categoría del producto.
        """
        self.db = db
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria

    # ──────────────────────────────────────────────
    # CRUD
    # ──────────────────────────────────────────────

    def guardar(self) -> int:
        """Inserta un nuevo producto en la BD y actualiza self.id."""
        sql = """
            INSERT INTO productos (nombre, precio, stock, categoria)
            VALUES (%s, %s, %s, %s)
        """
        self.id = self.db.ejecutar(sql, (self.nombre, self.precio,
                                         self.stock, self.categoria))
        return self.id

    def actualizar(self) -> None:
        """Actualiza el producto existente en la BD."""
        sql = """
            UPDATE productos
            SET nombre=%s, precio=%s, stock=%s, categoria=%s
            WHERE id=%s
        """
        self.db.ejecutar(sql, (self.nombre, self.precio,
                               self.stock, self.categoria, self.id))

    def eliminar(self) -> None:
        """Elimina el producto de la BD."""
        self.db.ejecutar("DELETE FROM productos WHERE id=%s", (self.id,))

    # ──────────────────────────────────────────────
    # CONSULTAS / INFORMES
    # ──────────────────────────────────────────────

    @classmethod
    def obtener_todos(cls, db: GestorBaseDatos) -> list[dict]:
        """Retorna todos los productos ordenados por nombre."""
        return db.consultar(
            "SELECT * FROM productos ORDER BY nombre ASC"
        )

    @classmethod
    def obtener_por_id(cls, db: GestorBaseDatos, id: int) -> dict | None:
        """Retorna un producto por su ID."""
        return db.consultar_uno(
            "SELECT * FROM productos WHERE id=%s", (id,)
        )

    @classmethod
    def valor_total_inventario(cls, db: GestorBaseDatos) -> float:
        """Calcula el valor total del inventario (precio × stock)."""
        resultado = db.consultar_uno(
            "SELECT COALESCE(SUM(precio * stock), 0) AS total FROM productos"
        )
        return float(resultado["total"]) if resultado else 0.0

    @classmethod
    def valor_por_categoria(cls, db: GestorBaseDatos) -> list[dict]:
        """Calcula el valor del inventario agrupado por categoría."""
        return db.consultar("""
            SELECT categoria,
                   SUM(precio * stock) AS valor_total,
                   COUNT(*) AS cantidad_productos
            FROM productos
            GROUP BY categoria
            ORDER BY valor_total DESC
        """)

    @classmethod
    def productos_stock_bajo(cls, db: GestorBaseDatos, limite: int = 5) -> list[dict]:
        """Retorna productos con stock menor o igual al límite."""
        return db.consultar(
            "SELECT * FROM productos WHERE stock <= %s ORDER BY stock ASC",
            (limite,)
        )

    @classmethod
    def buscar(cls, db: GestorBaseDatos, termino: str) -> list[dict]:
        """Búsqueda por nombre o categoría."""
        t = f"%{termino}%"
        return db.consultar(
            "SELECT * FROM productos WHERE nombre LIKE %s OR categoria LIKE %s",
            (t, t)
        )
