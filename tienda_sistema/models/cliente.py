"""
Módulo: cliente.py
Descripción: Clase Cliente con sus operaciones CRUD e historial de compras.
"""

from database.db_config import GestorBaseDatos


class Cliente:
    """
    Representa un cliente de la tienda y encapsula
    todas las operaciones sobre `clientes` e `historial_compras`.
    """

    def __init__(self, db: GestorBaseDatos,
                 id: int = None, nombre: str = "",
                 apellidos: str = "", email: str = ""):
        """
        Constructor del cliente.

        Args:
            db       : Instancia activa de GestorBaseDatos.
            id       : Identificador único (None para nuevos).
            nombre   : Nombre del cliente.
            apellidos: Apellidos del cliente.
            email    : Correo electrónico único.
        """
        self.db = db
        self.id = id
        self.nombre = nombre
        self.apellidos = apellidos
        self.email = email

    # ──────────────────────────────────────────────
    # CRUD CLIENTES
    # ──────────────────────────────────────────────

    def guardar(self) -> int:
        """Inserta un nuevo cliente en la BD y actualiza self.id."""
        sql = """
            INSERT INTO clientes (nombre, apellidos, email)
            VALUES (%s, %s, %s)
        """
        self.id = self.db.ejecutar(sql, (self.nombre, self.apellidos, self.email))
        return self.id

    def actualizar(self) -> None:
        """Actualiza el cliente existente en la BD."""
        sql = """
            UPDATE clientes
            SET nombre=%s, apellidos=%s, email=%s
            WHERE id=%s
        """
        self.db.ejecutar(sql, (self.nombre, self.apellidos, self.email, self.id))

    def eliminar(self) -> None:
        """Elimina el cliente (y su historial por CASCADE) de la BD."""
        self.db.ejecutar("DELETE FROM clientes WHERE id=%s", (self.id,))

    # ──────────────────────────────────────────────
    # HISTORIAL DE COMPRAS
    # ──────────────────────────────────────────────

    def agregar_compra(self, monto: float, descripcion: str = "") -> int:
        """Agrega un registro al historial de compras del cliente."""
        sql = """
            INSERT INTO historial_compras (cliente_id, monto, descripcion)
            VALUES (%s, %s, %s)
        """
        return self.db.ejecutar(sql, (self.id, monto, descripcion))

    def eliminar_compra(self, compra_id: int) -> None:
        """Elimina un registro específico del historial."""
        self.db.ejecutar(
            "DELETE FROM historial_compras WHERE id=%s AND cliente_id=%s",
            (compra_id, self.id)
        )

    def obtener_historial(self) -> list[dict]:
        """Retorna el historial de compras de este cliente."""
        return self.db.consultar(
            "SELECT * FROM historial_compras WHERE cliente_id=%s ORDER BY fecha DESC",
            (self.id,)
        )

    def total_compras(self) -> float:
        """Calcula el total acumulado de compras del cliente."""
        resultado = self.db.consultar_uno(
            "SELECT COALESCE(SUM(monto), 0) AS total FROM historial_compras WHERE cliente_id=%s",
            (self.id,)
        )
        return float(resultado["total"]) if resultado else 0.0

    # ──────────────────────────────────────────────
    # CONSULTAS DE CLASE
    # ──────────────────────────────────────────────

    @classmethod
    def obtener_todos(cls, db: GestorBaseDatos) -> list[dict]:
        """Retorna todos los clientes ordenados por apellido."""
        return db.consultar(
            "SELECT * FROM clientes ORDER BY apellidos, nombre ASC"
        )

    @classmethod
    def obtener_por_id(cls, db: GestorBaseDatos, id: int) -> dict | None:
        """Retorna un cliente por su ID."""
        return db.consultar_uno(
            "SELECT * FROM clientes WHERE id=%s", (id,)
        )

    @classmethod
    def buscar(cls, db: GestorBaseDatos, termino: str) -> list[dict]:
        """Búsqueda por nombre, apellido o email."""
        t = f"%{termino}%"
        return db.consultar(
            "SELECT * FROM clientes WHERE nombre LIKE %s OR apellidos LIKE %s OR email LIKE %s",
            (t, t, t)
        )

    # ──────────────────────────────────────────────
    # INFORMES GLOBALES
    # ──────────────────────────────────────────────

    @classmethod
    def informe_total_por_cliente(cls, db: GestorBaseDatos) -> list[dict]:
        """Retorna el total de compras por cliente (informe general)."""
        return db.consultar("""
            SELECT c.id, c.nombre, c.apellidos, c.email,
                   COALESCE(SUM(h.monto), 0) AS total_compras,
                   COUNT(h.id) AS num_compras
            FROM clientes c
            LEFT JOIN historial_compras h ON c.id = h.cliente_id
            GROUP BY c.id
            ORDER BY total_compras DESC
        """)

    @classmethod
    def valor_total_compras(cls, db: GestorBaseDatos) -> float:
        """Retorna el valor total de TODAS las compras registradas."""
        resultado = db.consultar_uno(
            "SELECT COALESCE(SUM(monto), 0) AS total FROM historial_compras"
        )
        return float(resultado["total"]) if resultado else 0.0
