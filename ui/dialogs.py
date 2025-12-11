import flet as ft
from flet import Colors, Icons
from database import db_manager


class LibroDialog(ft.AlertDialog):
    def __init__(self, libro=None, on_save=None):
        super().__init__()
        self.libro = libro
        self.on_save = on_save
        self.categorias = self.obtener_categorias()

        # Campos del formulario
        self.campo_isbn = ft.TextField(
            label="ISBN",
            required=True,
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        self.campo_titulo = ft.TextField(
            label="Título",
            required=True,
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        self.campo_autor = ft.TextField(
            label="Autor",
            required=True,
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        # Dropdown de categorías
        self.dropdown_categoria = ft.Dropdown(
            label="Categoría",
            options=[
                ft.dropdown.Option(str(cat['id']), cat['nombre'])
                for cat in self.categorias
            ],
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        self.campo_anio = ft.TextField(
            label="Año de publicación",
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50,
            keyboard_type=ft.KeyboardType.NUMBER
        )

        self.campo_editorial = ft.TextField(
            label="Editorial",
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        self.campo_cantidad = ft.TextField(
            label="Cantidad total",
            required=True,
            value="1",
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50,
            keyboard_type=ft.KeyboardType.NUMBER
        )

        self.campo_ubicacion = ft.TextField(
            label="Ubicación (ej: Estante A-12)",
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50
        )

        self.campo_stock_minimo = ft.TextField(
            label="Stock mínimo (alerta)",
            value="5",
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50,
            keyboard_type=ft.KeyboardType.NUMBER
        )

        # Si es edición, cargar datos existentes
        if libro:
            self.title = ft.Text("Editar Libro")
            self.campo_isbn.value = libro.isbn
            self.campo_titulo.value = libro.titulo
            self.campo_autor.value = libro.autor
            self.dropdown_categoria.value = str(libro.id_categoria)
            self.campo_anio.value = str(libro.anio_publicacion) if libro.anio_publicacion else ""
            self.campo_editorial.value = libro.editorial or ""
            self.campo_cantidad.value = str(libro.cantidad_total)
            self.campo_ubicacion.value = libro.ubicacion or ""
            self.campo_stock_minimo.value = str(libro.stock_minimo)
        else:
            self.title = ft.Text("Agregar Nuevo Libro")

        # Configurar contenido del diálogo
        self.content = ft.Container(
            content=ft.Column(
                controls=[
                    self.campo_isbn,
                    self.campo_titulo,
                    self.campo_autor,
                    self.dropdown_categoria,
                    ft.Row(
                        controls=[
                            self.campo_anio,
                            self.campo_editorial
                        ],
                        spacing=10
                    ),
                    ft.Row(
                        controls=[
                            self.campo_cantidad,
                            self.campo_stock_minimo
                        ],
                        spacing=10
                    ),
                    self.campo_ubicacion
                ],
                spacing=10,
                height=350,
                width=500,
                scroll=ft.ScrollMode.AUTO
            )
        )

        self.actions = [
            ft.TextButton("Cancelar", on_click=self.cancelar),
            ft.TextButton("Guardar", on_click=self.guardar)
        ]

    def obtener_categorias(self):
        """Obtiene todas las categorías de la base de datos"""
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id, nombre FROM categorias ORDER BY nombre')
            return [dict(row) for row in cursor.fetchall()]

    def cancelar(self, e):
        self.open = False
        self.page.update()

    def guardar(self, e):
        # Validar campos requeridos
        campos_requeridos = [
            (self.campo_isbn, "ISBN"),
            (self.campo_titulo, "Título"),
            (self.campo_autor, "Autor"),
            (self.campo_cantidad, "Cantidad total")
        ]

        for campo, nombre in campos_requeridos:
            if not campo.value or campo.value.strip() == "":
                self.mostrar_error(f"{nombre} es requerido")
                return

        if not self.dropdown_categoria.value:
            self.mostrar_error("Seleccione una categoría")
            return

        # Validar que cantidad sea número positivo
        try:
            cantidad = int(self.campo_cantidad.value)
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            self.mostrar_error("Cantidad debe ser un número positivo")
            return

        # Validar stock mínimo
        try:
            stock_minimo = int(self.campo_stock_minimo.value) if self.campo_stock_minimo.value else 5
            if stock_minimo < 0:
                raise ValueError
        except ValueError:
            self.mostrar_error("Stock mínimo debe ser un número positivo")
            return

        # Validar año si existe
        anio = None
        if self.campo_anio.value:
            try:
                anio = int(self.campo_anio.value)
                if anio < 1000 or anio > 2100:
                    raise ValueError
            except ValueError:
                self.mostrar_error("Año de publicación inválido")
                return

        # Preparar datos del libro
        libro_data = (
            self.campo_isbn.value.strip(),
            self.campo_titulo.value.strip(),
            self.campo_autor.value.strip(),
            int(self.dropdown_categoria.value),
            anio,
            self.campo_editorial.value.strip() if self.campo_editorial.value else None,
            cantidad,
            cantidad,  # cantidad_disponible = cantidad_total al inicio
            self.campo_ubicacion.value.strip() if self.campo_ubicacion.value else None,
            stock_minimo
        )

        # Llamar al callback para guardar
        if self.on_save:
            self.on_save(libro_data, self.libro.id if self.libro else None)

        self.open = False
        self.page.update()

    def mostrar_error(self, mensaje):
        """Muestra un mensaje de error en el diálogo"""
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(mensaje),
            bgcolor=Colors.RED
        )
        self.page.snack_bar.open = True
        self.page.update()