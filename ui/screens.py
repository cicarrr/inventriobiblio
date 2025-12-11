import flet as ft
from flet import Colors, Icons
from models import Libro
from database import db_manager
from ui.components import StatsCard


class DashboardScreen(ft.Column):
    def __init__(self, usuario):
        super().__init__()
        self.usuario = usuario
        self._inicializado = False

        # Contenedor para estadísticas
        self.stats_container = ft.Row(
            wrap=True,
            spacing=20,
            run_spacing=20
        )

        # Configurar controles principales
        self.spacing = 20
        self.controls = [
            ft.Row(
                controls=[
                    ft.Text(
                        f"Bienvenido, {self.usuario['nombre']}",
                        size=30,
                        weight=ft.FontWeight.BOLD
                    )
                ]
            ),
            ft.Divider(height=20),
            self.stats_container,
            ft.Divider(height=30),
            ft.Row(
                controls=[
                    ft.Text("Distribución por Categoría", size=20, weight=ft.FontWeight.BOLD)
                ]
            ),
            ft.Container(
                content=self._crear_grafico_categorias(),
                height=300,
                border=ft.border.all(1, Colors.GREY_400),
                border_radius=8,
                padding=10
            )
        ]

    def did_mount(self):
        """Se ejecuta cuando el control se agrega a la página"""
        self._inicializado = True
        self.cargar_estadisticas()

    def cargar_estadisticas(self):
        """Carga estadísticas desde la base de datos"""
        if not self._inicializado:
            return

        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()

                # Total libros
                cursor.execute('SELECT COUNT(*) as total FROM libros')
                total_libros = cursor.fetchone()['total'] or 0

                # Libros disponibles
                cursor.execute('SELECT SUM(cantidad_disponible) as disponibles FROM libros')
                disponibles = cursor.fetchone()['disponibles'] or 0

                # Libros prestados
                prestados = total_libros - disponibles if total_libros else 0

                # Libros con stock bajo
                cursor.execute('SELECT COUNT(*) as stock_bajo FROM libros WHERE cantidad_disponible <= stock_minimo')
                stock_bajo = cursor.fetchone()['stock_bajo'] or 0

            # Actualizar UI
            self.stats_container.controls = [
                StatsCard("Total Libros", total_libros, Icons.BOOK, Colors.BLUE),
                StatsCard("Disponibles", disponibles, Icons.BOOKMARK_ADD, Colors.GREEN),
                StatsCard("Prestados", prestados, Icons.BOOKMARK_REMOVE, Colors.ORANGE),
                StatsCard("Stock Bajo", stock_bajo, Icons.WARNING, Colors.RED, "Necesitan atención")
            ]

            # Solo actualizar si está en la página
            if self.page:
                self.update()

        except Exception as e:
            print(f"Error al cargar estadísticas: {e}")

    def _crear_grafico_categorias(self):
        """Crea gráfico de barras con datos reales"""
        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT c.nombre, COUNT(l.id) as cantidad
                    FROM categorias c
                    LEFT JOIN libros l ON c.id = l.id_categoria
                    GROUP BY c.id
                    ORDER BY cantidad DESC
                    LIMIT 8
                ''')
                data = [dict(row) for row in cursor.fetchall()]

            if data and any(item['cantidad'] for item in data):
                max_val = max([item['cantidad'] or 0 for item in data])

                return ft.BarChart(
                    bar_groups=[
                        ft.BarChartGroup(
                            x=i,
                            bar_rods=[
                                ft.BarChartRod(
                                    from_y=0,
                                    to_y=item['cantidad'] or 0,
                                    width=25,
                                    color=Colors.BLUE_500,
                                    tooltip=f"{item['nombre']}: {item['cantidad'] or 0}",
                                    border_radius=4
                                )
                            ]
                        )
                        for i, item in enumerate(data)
                    ],
                    border=ft.border.all(1, Colors.GREY_400),
                    left_axis=ft.ChartAxis(
                        labels_size=40,
                        title=ft.Text("Cantidad")
                    ),
                    bottom_axis=ft.ChartAxis(
                        labels=[
                            ft.ChartAxisLabel(
                                value=i,
                                label=ft.Text(item['nombre'][:8] + '...' if len(item['nombre']) > 8 else item['nombre'])
                            )
                            for i, item in enumerate(data)
                        ],
                        labels_size=40
                    ),
                    horizontal_grid_lines=ft.ChartGridLines(
                        interval=max(1, max_val // 5) if max_val > 0 else 1,
                        color=Colors.GREY_300
                    ),
                    tooltip_bgcolor=ft.colors.with_opacity(0.8, Colors.BLACK),
                    max_y=max_val + 2 if max_val > 0 else 10,
                    expand=True
                )
        except Exception as e:
            print(f"Error al crear gráfico: {e}")

        # Gráfico por defecto si hay error o no hay datos
        return ft.Container(
            content=ft.Column([
                ft.Icon(Icons.PIE_CHART, size=50, color=Colors.BLUE_GREY_300),
                ft.Text("Cargando datos...", size=16)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            alignment=ft.alignment.center
        )


class LibrosScreen(ft.Column):
    def __init__(self):
        super().__init__()
        self.libros = []
        self.filtro = ""
        self._inicializado = False

        # Campo de búsqueda
        self.search_field = ft.TextField(
            label="Buscar libros",
            prefix_icon=Icons.SEARCH,
            on_change=self.buscar_libros,
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50,
            expand=True
        )

        # DataTable
        self.data_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("Título")),
                ft.DataColumn(ft.Text("Autor")),
                ft.DataColumn(ft.Text("ISBN")),
                ft.DataColumn(ft.Text("Categoría")),
                ft.DataColumn(ft.Text("Disponible")),
                ft.DataColumn(ft.Text("Total")),
                ft.DataColumn(ft.Text("Acciones"))
            ],
            rows=[],
            width=1000
        )

        # Configurar controles principales
        self.spacing = 20
        self.controls = [
            ft.Row(
                controls=[
                    ft.Text("Gestión de Libros", size=30, weight=ft.FontWeight.BOLD),
                    ft.ElevatedButton(
                        "Agregar Libro",
                        icon=Icons.ADD,
                        on_click=self.agregar_libro
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            ft.Row(
                controls=[
                    self.search_field,
                    ft.IconButton(
                        icon=Icons.REFRESH,
                        tooltip="Actualizar",
                        on_click=lambda e: self.cargar_libros()
                    )
                ]
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Lista de Libros", size=20, weight=ft.FontWeight.BOLD),
                        ft.Container(
                            content=self.data_table,
                            border=ft.border.all(1, Colors.GREY_400),
                            border_radius=8,
                            padding=10
                        )
                    ]
                )
            )
        ]

    def did_mount(self):
        """Se ejecuta cuando el control se agrega a la página"""
        self._inicializado = True
        self.cargar_libros()

    def cargar_libros(self):
        """Carga libros desde la base de datos"""
        if not self._inicializado:
            return

        try:
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
                query = '''
                    SELECT l.*, c.nombre as categoria_nombre 
                    FROM libros l 
                    LEFT JOIN categorias c ON l.id_categoria = c.id
                '''

                if self.filtro:
                    query += ''' WHERE l.titulo LIKE ? OR l.autor LIKE ? 
                               OR l.isbn LIKE ? OR c.nombre LIKE ?'''
                    like_filtro = f'%{self.filtro}%'
                    cursor.execute(query, (like_filtro, like_filtro, like_filtro, like_filtro))
                else:
                    cursor.execute(query)

                self.libros = [Libro.from_dict(dict(row)) for row in cursor.fetchall()]
                self._actualizar_tabla()

        except Exception as e:
            print(f"Error al cargar libros: {e}")
            self.mostrar_mensaje(f"Error al cargar libros: {e}", Colors.RED)

    def buscar_libros(self, e):
        """Filtra libros según texto de búsqueda"""
        self.filtro = e.control.value
        self.cargar_libros()

    def _actualizar_tabla(self):
        """Actualiza las filas de la tabla"""
        if not self._inicializado or self.page is None:
            return

        self.data_table.rows = []

        for libro in self.libros:
            stock_color = (
                Colors.GREEN if libro.cantidad_disponible > libro.stock_minimo
                else Colors.RED if libro.cantidad_disponible == 0
                else Colors.ORANGE
            )

            self.data_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(libro.id))),
                        ft.DataCell(ft.Text(libro.titulo)),
                        ft.DataCell(ft.Text(libro.autor)),
                        ft.DataCell(ft.Text(libro.isbn)),
                        ft.DataCell(ft.Text(libro.categoria_nombre or "Sin categoría")),
                        ft.DataCell(
                            ft.Text(
                                str(libro.cantidad_disponible),
                                color=stock_color,
                                weight=ft.FontWeight.BOLD
                            )
                        ),
                        ft.DataCell(ft.Text(str(libro.cantidad_total))),
                        ft.DataCell(
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        icon=Icons.EDIT,
                                        tooltip="Editar",
                                        on_click=lambda e, l=libro: self.editar_libro(l)
                                    ),
                                    ft.IconButton(
                                        icon=Icons.DELETE,
                                        tooltip="Eliminar",
                                        icon_color=Colors.RED,
                                        on_click=lambda e, l=libro: self.eliminar_libro(l)
                                    )
                                ],
                                spacing=5
                            )
                        )
                    ]
                )
            )

        # Actualizar solo si está en la página
        if self.page:
            self.update()

    def agregar_libro(self, e=None):
        """Muestra mensaje para agregar libro"""
        if self.page is None:
            return

        self.mostrar_mensaje("Para agregar libros, implementa ui/dialogs.py", Colors.BLUE)

    def editar_libro(self, libro):
        """Muestra mensaje para editar libro"""
        if self.page is None:
            return

        self.mostrar_mensaje(f"Editando libro: {libro.titulo}", Colors.BLUE)

    def eliminar_libro(self, libro):
        """Elimina un libro con confirmación"""
        if self.page is None:
            return

        def confirmar_eliminar(e):
            try:
                with db_manager.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM libros WHERE id=?', (libro.id,))

                self.mostrar_mensaje(f"Libro '{libro.titulo}' eliminado", Colors.GREEN)
                self.cargar_libros()
                self.page.dialog.open = False
                self.page.update()

            except Exception as ex:
                self.mostrar_mensaje(f"Error al eliminar: {str(ex)}", Colors.RED)

        # Diálogo de confirmación
        dialog = ft.AlertDialog(
            title=ft.Text("Confirmar eliminación"),
            content=ft.Text(f"¿Eliminar el libro '{libro.titulo}'?\nEsta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(self.page.dialog, 'open', False)),
                ft.TextButton("Eliminar", on_click=confirmar_eliminar, style=ft.ButtonStyle(color=Colors.RED))
            ]
        )

        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def mostrar_mensaje(self, texto, color=Colors.BLUE):
        """Muestra un mensaje al usuario"""
        if self.page:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(texto),
                bgcolor=color
            )
            self.page.snack_bar.open = True
            self.page.update()


# Clase adicional si necesitas ReportesScreen
class ReportesScreen(ft.Column):
    def __init__(self):
        super().__init__()

        self.controls = [
            ft.Text("Reportes y Estadísticas", size=30, weight=ft.FontWeight.BOLD),
            ft.Divider(height=20),
            ft.Text("Módulo de reportes - En desarrollo", size=16),
            ft.Container(
                content=ft.Column([
                    ft.Icon(Icons.BAR_CHART, size=100, color=Colors.BLUE_GREY_300),
                    ft.Text("Próximamente: Gráficos avanzados y reportes detallados", size=14)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=50,
                alignment=ft.alignment.center
            )
        ]