import flet as ft
from flet import Colors, Icons
from auth import AuthController, LoginScreen, RegisterScreen
from ui.screens import DashboardScreen, LibrosScreen
from reports.pdf_export import exportar_libros_pdf



def main(page: ft.Page):
    # Configuración de la página
    page.title = "Sistema de Gestión de Biblioteca Pública"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=Colors.BLUE)
    page.dark_theme = ft.Theme(color_scheme_seed=Colors.BLUE)
    page.window_width = 1200
    page.window_height = 800
    page.window_min_width = 800
    page.window_min_height = 600
    page.padding = 0

    # Controlador de autenticación
    auth_controller = AuthController(page)

    # Funciones auxiliares
    def mostrar_mensaje(texto, color=Colors.BLUE):
        """Muestra un mensaje al usuario"""
        page.snack_bar = ft.SnackBar(
            content=ft.Text(texto),
            bgcolor=color
        )
        page.snack_bar.open = True
        page.update()

    def generar_pdf(e):
        """Genera reporte PDF"""
        try:
            exportar_libros_pdf()
            mostrar_mensaje("✓ Reporte PDF generado exitosamente", Colors.GREEN)
        except Exception as ex:
            mostrar_mensaje(f"Error al generar PDF: {str(ex)}", Colors.RED)

    def generar_excel(e):
        """Genera reporte Excel"""
        try:
            exportar_libros_excel()
            mostrar_mensaje("✓ Reporte Excel generado exitosamente", Colors.GREEN)
        except Exception as ex:
            mostrar_mensaje(f"Error al generar Excel: {str(ex)}", Colors.RED)

    def cerrar_sesion(e):
        """Cierra la sesión del usuario"""
        auth_controller.logout()
        page.go("/login")

    def toggle_theme(e):
        """Cambia entre tema claro y oscuro"""
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        page.update()

    def route_change(e):
        page.views.clear()
        usuario_autenticado = auth_controller.verificar_autenticacion()

        # ========== PANTALLA DE LOGIN ==========
        if page.route == "/" or page.route == "/login":
            if usuario_autenticado:
                page.go("/dashboard")
            else:
                page.views.append(
                    ft.View(
                        "/login",
                        [
                            ft.Container(
                                content=LoginScreen(
                                    auth_controller,
                                    on_login_success=lambda usuario: page.go("/dashboard")
                                ),
                                alignment=ft.alignment.center,
                                expand=True
                            )
                        ],
                        padding=0
                    )
                )

        # ========== PANTALLA DE REGISTRO ==========
        elif page.route == "/register":
            page.views.append(
                ft.View(
                    "/register",
                    [
                        ft.Container(
                            content=RegisterScreen(
                                auth_controller,
                                on_register_success=lambda: page.go("/login")
                            ),
                            alignment=ft.alignment.center,
                            expand=True
                        )
                    ],
                    padding=0
                )
            )

        # ========== PANTALLA DASHBOARD ==========
        elif page.route == "/dashboard":
            if not usuario_autenticado:
                page.go("/login")
                return

            # MENÚ LATERAL
            menu_lateral = ft.Container(
                width=220,
                padding=ft.padding.all(15),
                bgcolor=Colors.BLUE_GREY_50,
                content=ft.Column(
                    controls=[
                        # Logo y título
                        ft.Row(
                            controls=[
                                ft.Icon(Icons.LIBRARY_BOOKS, color=Colors.BLUE, size=28),
                                ft.Text("Biblioteca", weight=ft.FontWeight.BOLD, size=18)
                            ],
                            spacing=10
                        ),
                        ft.Divider(height=25, color=Colors.GREY_300),

                        # Opciones del menú
                        ft.ElevatedButton(
                            "📊 Dashboard",
                            icon=Icons.DASHBOARD,
                            width=190,
                            on_click=lambda e: page.go("/dashboard"),
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.ElevatedButton(
                            "📚 Gestión de Libros",
                            icon=Icons.BOOK,
                            width=190,
                            on_click=lambda e: page.go("/libros"),
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.Text("Reportes", size=14, weight=ft.FontWeight.BOLD, color=Colors.BLUE_GREY_700),

                        ft.ElevatedButton(
                            "📄 Reporte PDF",
                            icon=Icons.PICTURE_AS_PDF,
                            width=190,
                            on_click=generar_pdf,
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.ElevatedButton(
                            "📊 Reporte Excel",
                            icon=Icons.TABLE_CHART,
                            width=190,
                            on_click=generar_excel,
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(f"Usuario:", size=12, color=Colors.BLUE_GREY_600),
                                    ft.Text(usuario_autenticado['nombre'], size=14, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Rol: {usuario_autenticado['rol']}", size=12, color=Colors.BLUE_GREY_600),
                                ],
                                spacing=5
                            ),
                            padding=ft.padding.all(10),
                            bgcolor=Colors.BLUE_GREY_100,
                            border_radius=8
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.ElevatedButton(
                            "🚪 Cerrar Sesión",
                            icon=Icons.LOGOUT,
                            width=190,
                            on_click=cerrar_sesion,
                            style=ft.ButtonStyle(
                                color=Colors.RED,
                                bgcolor=Colors.RED_50
                            )
                        )
                    ],
                    spacing=12
                )
            )

            # Contenido principal - Dashboard
            dashboard = DashboardScreen(usuario_autenticado)

            page.views.append(
                ft.View(
                    "/dashboard",
                    [
                        ft.AppBar(
                            title=ft.Text(f"Dashboard - Biblioteca Pública", size=18),
                            center_title=False,
                            bgcolor=Colors.BLUE_GREY_50,
                            elevation=1,
                            actions=[
                                ft.IconButton(
                                    Icons.LIGHT_MODE,
                                    tooltip="Cambiar tema",
                                    on_click=toggle_theme
                                )
                            ]
                        ),
                        ft.Row(
                            [
                                menu_lateral,
                                ft.VerticalDivider(width=1, color=Colors.GREY_300),
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            dashboard
                                        ],
                                        scroll=ft.ScrollMode.AUTO,
                                        expand=True
                                    ),
                                    padding=25,
                                    expand=True
                                )
                            ],
                            expand=True
                        )
                    ],
                    padding=0
                )
            )

        # ========== PANTALLA GESTIÓN DE LIBROS ==========
        elif page.route == "/libros":
            if not usuario_autenticado:
                page.go("/login")
                return

            # MENÚ LATERAL (mismo que dashboard pero con libro activo)
            menu_lateral = ft.Container(
                width=220,
                padding=ft.padding.all(15),
                bgcolor=Colors.BLUE_GREY_50,
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(Icons.LIBRARY_BOOKS, color=Colors.BLUE, size=28),
                                ft.Text("Biblioteca", weight=ft.FontWeight.BOLD, size=18)
                            ],
                            spacing=10
                        ),
                        ft.Divider(height=25, color=Colors.GREY_300),

                        ft.ElevatedButton(
                            "📊 Dashboard",
                            icon=Icons.DASHBOARD,
                            width=190,
                            on_click=lambda e: page.go("/dashboard"),
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.ElevatedButton(
                            "📚 Gestión de Libros",
                            icon=Icons.BOOK,
                            width=190,
                            on_click=lambda e: page.go("/libros"),
                            style=ft.ButtonStyle(
                                color=Colors.WHITE,
                                bgcolor=Colors.BLUE_500  # Activo
                            )
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.Text("Reportes", size=14, weight=ft.FontWeight.BOLD, color=Colors.BLUE_GREY_700),

                        ft.ElevatedButton(
                            "📄 Reporte PDF",
                            icon=Icons.PICTURE_AS_PDF,
                            width=190,
                            on_click=generar_pdf,
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.ElevatedButton(
                            "📊 Reporte Excel",
                            icon=Icons.TABLE_CHART,
                            width=190,
                            on_click=generar_excel,
                            style=ft.ButtonStyle(
                                color=Colors.BLUE,
                                bgcolor=Colors.BLUE_GREY_100
                            )
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(f"Usuario:", size=12, color=Colors.BLUE_GREY_600),
                                    ft.Text(usuario_autenticado['nombre'], size=14, weight=ft.FontWeight.BOLD),
                                ],
                                spacing=5
                            ),
                            padding=ft.padding.all(10),
                            bgcolor=Colors.BLUE_GREY_100,
                            border_radius=8
                        ),

                        ft.Divider(height=20, color=Colors.GREY_300),

                        ft.ElevatedButton(
                            "🚪 Cerrar Sesión",
                            icon=Icons.LOGOUT,
                            width=190,
                            on_click=cerrar_sesion,
                            style=ft.ButtonStyle(
                                color=Colors.RED,
                                bgcolor=Colors.RED_50
                            )
                        )
                    ],
                    spacing=12
                )
            )

            # Contenido principal - Gestión de Libros
            libros_screen = LibrosScreen()

            page.views.append(
                ft.View(
                    "/libros",
                    [
                        ft.AppBar(
                            title=ft.Text(f"Gestión de Libros - Biblioteca Pública", size=18),
                            center_title=False,
                            bgcolor=Colors.BLUE_GREY_50,
                            elevation=1,
                            leading=ft.IconButton(
                                Icons.ARROW_BACK,
                                tooltip="Volver al Dashboard",
                                on_click=lambda e: page.go("/dashboard")
                            ),
                            actions=[
                                ft.IconButton(
                                    Icons.LIGHT_MODE,
                                    tooltip="Cambiar tema",
                                    on_click=toggle_theme
                                )
                            ]
                        ),
                        ft.Row(
                            [
                                menu_lateral,
                                ft.VerticalDivider(width=1, color=Colors.GREY_300),
                                ft.Container(
                                    content=libros_screen,
                                    padding=25,
                                    expand=True
                                )
                            ],
                            expand=True
                        )
                    ],
                    padding=0
                )
            )

        page.update()

    def view_pop(e):
        """Maneja la navegación hacia atrás"""
        if len(page.views) > 1:
            page.views.pop()
            top_view = page.views[-1]
            page.go(top_view.route)

    # Configurar manejadores de eventos
    page.on_route_change = route_change
    page.on_view_pop = view_pop

    # Inicializar aplicación
    page.go("/")


if __name__ == "__main__":
    ft.app(target=main)