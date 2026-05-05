"""
Módulo: db_config.py
Descripción: Configuración de conexión a la base de datos MySQL (phpMyAdmin/localhost)
"""

import mysql.connector
from mysql.connector import Error


class GestorBaseDatos:
    """
    Clase responsable de gestionar la conexión y operaciones
    con la base de datos MySQL.
    """

    # Configuración de conexión
    HOST = "localhost"
    USER = "root"
    PASSWORD = ""          # Cambia si tienes contraseña en phpMyAdmin
    DATABASE = "tienda_db"
    PORT = 3306

    def __init__(self):
        """Constructor: inicializa la conexión y crea las tablas si no existen."""
        self.conexion = None
        self.cursor = None
        self._conectar()
        self._crear_base_datos()
        self._crear_tablas()

    # ──────────────────────────────────────────────
    # CONEXIÓN
    # ──────────────────────────────────────────────

    def _conectar(self):
        """Establece la conexión con MySQL."""
        try:
            self.conexion = mysql.connector.connect(
                host=self.HOST,
                user=self.USER,
                password=self.PASSWORD,
                port=self.PORT,
                autocommit=True
            )
            self.cursor = self.conexion.cursor(dictionary=True)
            print("[DB] Conexión exitosa con MySQL.")
        except Error as e:
            raise ConnectionError(f"[DB] No se pudo conectar a MySQL: {e}")

    def _crear_base_datos(self):
        """Crea la base de datos si no existe y la selecciona."""
        self.cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{self.DATABASE}` "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
        )
        self.cursor.execute(f"USE `{self.DATABASE}`;")

    def _crear_tablas(self):
        """Crea las tablas necesarias si no existen."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                nombre      VARCHAR(150)   NOT NULL,
                precio      DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
                stock       INT            NOT NULL DEFAULT 0,
                categoria   VARCHAR(100)   NOT NULL,
                created_at  TIMESTAMP      DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB;
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                nombre      VARCHAR(100)   NOT NULL,
                apellidos   VARCHAR(150)   NOT NULL,
                email       VARCHAR(200)   NOT NULL UNIQUE,
                created_at  TIMESTAMP      DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB;
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS historial_compras (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                cliente_id  INT            NOT NULL,
                monto       DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
                descripcion VARCHAR(255),
                fecha       TIMESTAMP      DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
            ) ENGINE=InnoDB;
        """)
        print("[DB] Tablas verificadas/creadas correctamente.")

    # ──────────────────────────────────────────────
    # OPERACIONES GENÉRICAS
    # ──────────────────────────────────────────────

    def ejecutar(self, sql: str, params: tuple = ()):
        """Ejecuta una sentencia SQL sin retorno de filas (INSERT/UPDATE/DELETE)."""
        try:
            self.cursor.execute(sql, params)
            return self.cursor.lastrowid
        except Error as e:
            raise RuntimeError(f"[DB] Error al ejecutar: {e}\nSQL: {sql}")

    def consultar(self, sql: str, params: tuple = ()) -> list:
        """Ejecuta una consulta SELECT y retorna lista de dicts."""
        try:
            self.cursor.execute(sql, params)
            return self.cursor.fetchall()
        except Error as e:
            raise RuntimeError(f"[DB] Error al consultar: {e}\nSQL: {sql}")

    def consultar_uno(self, sql: str, params: tuple = ()) -> dict | None:
        """Ejecuta una consulta SELECT y retorna el primer resultado."""
        try:
            self.cursor.execute(sql, params)
            return self.cursor.fetchone()
        except Error as e:
            raise RuntimeError(f"[DB] Error al consultar: {e}\nSQL: {sql}")

    def cerrar(self):
        """Cierra la conexión con la base de datos."""
        if self.cursor:
            self.cursor.close()
        if self.conexion and self.conexion.is_connected():
            self.conexion.close()
            print("[DB] Conexión cerrada.")
