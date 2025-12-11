import flet as ft
from flet import Colors, Icons
import re


# Validadores básicos
def validar_email(email):
    """Email inválido"""
    if not email:
        return True
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))


def validar_longitud(min_len, max_len):
    def validator(text):
        """Longitud debe estar entre {min_len} y {max_len} caracteres"""
        if not text:
            return True
        return min_len <= len(text) <= max_len

    return validator


class ValidatedTextField(ft.Column):
    def __init__(self, label, hint_text=None, required=False,
                 validators=None, on_change=None, password=False,
                 keyboard_type=ft.KeyboardType.TEXT):
        super().__init__()
        self.label = label
        self.required = required
        self.validators = validators or []
        self.error_text = ft.Text(visible=False, color=Colors.RED, size=12)

        self.text_field = ft.TextField(
            label=label,
            hint_text=hint_text,
            password=password,
            keyboard_type=keyboard_type,
            on_change=self._on_change,
            border_color=Colors.GREY_400,  # CAMBIADO: Colors.GREY_400
            border_radius=8,
            filled=True,
            bgcolor=Colors.BLUE_GREY_50  # CAMBIADO: Colors.BLUE_GREY_50
        )

        self.on_change_callback = on_change

        # Configurar controles
        self.spacing = 0
        self.controls = [self.text_field, self.error_text]

    def _on_change(self, e):
        if self.on_change_callback:
            self.on_change_callback(e)
        self.validate()

    def validate(self):
        value = self.value

        if self.required and (value is None or value.strip() == ''):
            self.error_text.value = f"{self.label} es requerido"
            self.error_text.visible = True
            self.update()
            return False

        for validator in self.validators:
            if not validator(value):
                self.error_text.value = validator.__doc__
                self.error_text.visible = True
                self.update()
                return False

        self.error_text.visible = False
        self.update()
        return True

    @property
    def value(self):
        return self.text_field.value

    @value.setter
    def value(self, val):
        self.text_field.value = val
        self.update()


class BookCard(ft.Column):
    def __init__(self, libro, on_edit=None, on_delete=None, on_stock=None):
        super().__init__()
        self.libro = libro
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_stock = on_stock

        self.stock_color = (
            Colors.GREEN if libro.cantidad_disponible > libro.stock_minimo
            else Colors.RED if libro.cantidad_disponible == 0
            else Colors.ORANGE
        )

        # Configurar controles
        self.controls = [
            ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.ListTile(
                                leading=ft.Icon(Icons.BOOK, color=self.stock_color),
                                title=ft.Text(self.libro.titulo, weight=ft.FontWeight.BOLD),
                                subtitle=ft.Column(
                                    controls=[
                                        ft.Text(f"Autor: {self.libro.autor}"),
                                        ft.Text(f"ISBN: {self.libro.isbn}"),
                                        ft.Text(f"Categoría: {self.libro.categoria_nombre or 'Sin categoría'}"),
                                        ft.Row(
                                            controls=[
                                                ft.Text("Disponibles:"),
                                                ft.Text(
                                                    f"{self.libro.cantidad_disponible}/{self.libro.cantidad_total}",
                                                    color=self.stock_color,
                                                    weight=ft.FontWeight.BOLD
                                                )
                                            ]
                                        )
                                    ],
                                    spacing=2
                                )
                            ),
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        icon=Icons.EDIT,
                                        tooltip="Editar",
                                        on_click=lambda e: self.on_edit(self.libro) if self.on_edit else None
                                    ),
                                    ft.IconButton(
                                        icon=Icons.INVENTORY,
                                        tooltip="Gestionar Stock",
                                        on_click=lambda e: self.on_stock(self.libro) if self.on_stock else None
                                    ),
                                    ft.IconButton(
                                        icon=Icons.DELETE,
                                        tooltip="Eliminar",
                                        icon_color=Colors.RED,
                                        on_click=lambda e: self.on_delete(self.libro) if self.on_delete else None
                                    )
                                ],
                                alignment=ft.MainAxisAlignment.END
                            )
                        ]
                    ),
                    padding=10,
                    border_radius=8
                )
            )
        ]


class StatsCard(ft.Column):
    def __init__(self, title, value, icon, color, subtitle=None):
        super().__init__()
        self.title = title
        self.value = value
        self.icon = icon
        self.color = color
        self.subtitle = subtitle

        # Configurar controles
        self.controls = [
            ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(self.icon, color=self.color, size=24),
                                    ft.Text(self.title, weight=ft.FontWeight.BOLD)
                                ]
                            ),
                            ft.Text(str(self.value), size=24, weight=ft.FontWeight.BOLD),
                            ft.Text(self.subtitle, size=12, color=Colors.BLUE_GREY_500)
                            if self.subtitle else ft.Container()
                        ],
                        spacing=10
                    ),
                    padding=20,
                    width=200
                )
            )
        ]