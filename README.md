Sistema de Gestión de Biblioteca Pública
Descripción del Proyecto
Sistema de gestión de inventario de libros para bibliotecas públicas desarrollado en Python con interfaz gráfica Flet. El sistema digitaliza completamente el control de libros, préstamos y reportes, reemplazando sistemas manuales basados en papel.

Características Principales
Autenticación y Seguridad
Sistema de registro e inicio de sesión con roles (administrador/usuario)

Encriptación de contraseñas con hash SHA-256

Control de acceso por roles de usuario

Gestión de Libros (CRUD Completo)
Agregar, editar, eliminar y buscar libros

Validación en tiempo real de campos (ISBN, año, stock)

Control de stock con alertas automáticas

Categorización de libros por género/temática

Reportes y Exportación
Generación de reportes en formato PDF (ReportLab)

Exportación a Excel con formato profesional (OpenPyXL)

Estadísticas visuales con gráficos nativos de Flet

Dashboard con métricas clave del inventario

Interfaz de Usuario
Diseño responsive que funciona en Windows, macOS y Linux

Navegación intuitiva con menú lateral

Temas claro/oscuro intercambiables

Componentes reutilizables y personalizados

Tecnologías Utilizadas
Python 3.13 - Lenguaje de programación principal

Flet 0.28.3 - Framework para interfaz gráfica multiplataforma

SQLite - Base de datos embebida

ReportLab 4.2.0 - Generación de documentos PDF

OpenPyXL 3.1.2 - Manipulación de archivos Excel

Pillow 10.3.0 - Procesamiento de imágenes

Requisitos del Sistema
Python 3.13 o superior

4GB RAM mínimo

500MB espacio en disco

Sistema operativo: Windows 10/11, macOS 10.15+, o Linux moderno

Instalación y Configuración
1. Clonar o descargar el proyecto
text
git clone <url-del-repositorio>
cd INVENTARIO
2. Crear entorno virtual (recomendado)
text
python -m venv venv
Activación del entorno virtual:
Windows:

text
venv\Scripts\activate
macOS/Linux:

text
source venv/bin/activate
3. Instalar dependencias
text
pip install flet==0.28.3 openpyxl==3.1.2 reportlab==4.2.0 pillow==10.3.0 typing-extensions==4.11.0
4. Configurar la base de datos
La base de datos SQLite se crea automáticamente al ejecutar la aplicación por primera vez. Se incluyen:

Tablas: usuarios, libros, categorías, movimientos, préstamos

Datos iniciales: categorías predeterminadas

Usuario administrador por defecto (admin/admin123)

5. Ejecutar la aplicación
text
python main.py
Estructura del Proyecto
text
INVENTARIO/
├── main.py                 # Punto de entrada principal
├── auth.py                # Módulo de autenticación
├── database.py            # Gestión de base de datos SQLite
├── models.py              # Modelos de datos
├── requirements.txt       # Dependencias del proyecto
│
├── ui/                    # Interfaz de usuario
│   ├── components.py      # Componentes reutilizables
│   ├── screens.py         # Pantallas principales
│   └── dialogs.py         # Diálogos y formularios
│
├── utils/                 # Utilidades
│   ├── validators.py      # Validación de formularios
│   └── helpers.py         # Funciones auxiliares
│
└── reports/               # Generación de reportes
    ├── pdf_export.py      # Exportación a PDF
    └── excel_export.py    # Exportación a Excel
Uso de la Aplicación
Primeros Pasos
Iniciar la aplicación con python main.py

Iniciar sesión con las credenciales por defecto:

Usuario: admin

Contraseña: admin123

Registrar nuevos usuarios desde la pantalla de registro

Gestión de Libros
Navegar a "Gestión de Libros" desde el menú lateral

Agregar nuevos libros con el botón "Agregar Libro"

Buscar libros por título, autor, ISBN o categoría

Editar o eliminar libros existentes desde la tabla

Control de Stock
El sistema muestra alertas visuales cuando el stock está bajo

Las cantidades disponibles se actualizan automáticamente

Historial completo de movimientos de stock

Generación de Reportes
Desde el menú lateral, seleccionar "Reporte PDF" o "Reporte Excel"

Los archivos se generan en la carpeta del proyecto

Los reportes incluyen toda la información del inventario

Características Técnicas
Base de Datos
SQLite con 5 tablas relacionadas

Índices optimizados para búsquedas rápidas

Transacciones atómicas para operaciones críticas

Backup automático de la base de datos

Validación de Datos
Validación de ISBN (10 o 13 dígitos)

Validación de email con expresiones regulares

Validación de años de publicación

Control de stock negativo

Arquitectura
Patrón MVC adaptado para Flet

Separación clara entre lógica y presentación

Componentes reutilizables

Manejo de errores robusto

Solución de Problemas
Problemas Comunes
Error al iniciar la aplicación

Verificar que todas las dependencias estén instaladas

Asegurarse de usar Python 3.13

Revisar que el archivo biblioteca.db tenga permisos de escritura

No se pueden agregar libros

Verificar la conexión a la base de datos

Asegurarse de que el ISBN no esté duplicado

Comprobar que todos los campos requeridos estén completos

Error al generar reportes

Verificar que OpenPyXL y ReportLab estén instalados

Comprobar permisos de escritura en la carpeta del proyecto

Asegurarse de que haya libros registrados para reportar

Recuperación de Base de Datos
La aplicación crea automáticamente una copia de seguridad diaria en backup/biblioteca_backup_YYYYMMDD.db.

Créditos y Licencia
Desarrollado por
Sistema de Gestión de Biblioteca Pública - Proyecto educativo

Tecnologías
Python: https://www.python.org/

Flet: https://flet.dev/

SQLite: https://www.sqlite.org/

ReportLab: https://www.reportlab.com/

OpenPyXL: https://openpyxl.readthedocs.io/
