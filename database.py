import sqlite3
from contextlib import contextmanager
from datetime import datetime
import hashlib



class DatabaseManager:
    def __init__(self, db_path="biblioteca.db"):
        self.db_path = db_path
        self.init_database()

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Tabla de usuarios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    rol TEXT DEFAULT 'usuario',
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    activo INTEGER DEFAULT 1
                )
            ''')

            # Tabla de categorías de libros
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT UNIQUE NOT NULL,
                    descripcion TEXT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de libros
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS libros (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    isbn TEXT UNIQUE NOT NULL,
                    titulo TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    id_categoria INTEGER,
                    anio_publicacion INTEGER,
                    editorial TEXT,
                    cantidad_total INTEGER DEFAULT 0,
                    cantidad_disponible INTEGER DEFAULT 0,
                    ubicacion TEXT,
                    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    stock_minimo INTEGER DEFAULT 5,
                    FOREIGN KEY (id_categoria) REFERENCES categorias(id)
                )
            ''')

            # Tabla de movimientos (entradas/salidas)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS movimientos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_libro INTEGER NOT NULL,
                    tipo TEXT CHECK(tipo IN ('entrada', 'salida', 'prestamo', 'devolucion')),
                    cantidad INTEGER NOT NULL,
                    motivo TEXT,
                    fecha_movimiento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    id_usuario INTEGER,
                    FOREIGN KEY (id_libro) REFERENCES libros(id),
                    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
                )
            ''')

            # Tabla de préstamos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS prestamos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_libro INTEGER NOT NULL,
                    id_usuario_prestamo INTEGER NOT NULL,
                    nombre_solicitante TEXT NOT NULL,
                    dni_solicitante TEXT NOT NULL,
                    fecha_prestamo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fecha_devolucion_estimada TIMESTAMP,
                    fecha_devolucion_real TIMESTAMP,
                    estado TEXT DEFAULT 'activo',
                    FOREIGN KEY (id_libro) REFERENCES libros(id),
                    FOREIGN KEY (id_usuario_prestamo) REFERENCES usuarios(id)
                )
            ''')

            # Índices para optimización
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_libros_titulo ON libros(titulo)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_libros_autor ON libros(autor)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_libros_categoria ON libros(id_categoria)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_movimientos_fecha ON movimientos(fecha_movimiento)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_prestamos_estado ON prestamos(estado)')

            # Insertar categorías por defecto
            categorias_default = [
                ('Ficción', 'Novelas de ficción'),
                ('Ciencia', 'Libros de ciencia'),
                ('Historia', 'Libros históricos'),
                ('Infantil', 'Libros para niños'),
                ('Tecnología', 'Libros de tecnología'),
                ('Arte', 'Libros de arte y cultura')
            ]

            cursor.executemany(
                'INSERT OR IGNORE INTO categorias (nombre, descripcion) VALUES (?, ?)',
                categorias_default
            )

            # Crear usuario admin por defecto (contraseña: admin123)
            admin_password = self._hash_password('admin123')
            cursor.execute('''
                INSERT OR IGNORE INTO usuarios 
                (username, email, password_hash, nombre, rol) 
                VALUES (?, ?, ?, ?, ?)
            ''', ('admin', 'admin@biblioteca.com', admin_password, 'Administrador', 'admin'))

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def verificar_usuario(self, username, password):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM usuarios WHERE username = ? AND activo = 1',
                (username,)
            )
            usuario = cursor.fetchone()

            if usuario and usuario['password_hash'] == self._hash_password(password):
                return dict(usuario)
        return None

    def registrar_usuario(self, username, email, password, nombre):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO usuarios (username, email, password_hash, nombre)
                    VALUES (?, ?, ?, ?)
                ''', (username, email, self._hash_password(password), nombre))
                return True
            except sqlite3.IntegrityError:
                return False

    def obtener_usuario_por_id(self, usuario_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM usuarios WHERE id = ?',
                (usuario_id,)
            )
            usuario = cursor.fetchone()
            return dict(usuario) if usuario else None


# Instancia global de la base de datos
db_manager = DatabaseManager()