from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Usuario:
    id: int
    username: str
    email: str
    nombre: str
    rol: str

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get('id'),
            username=data.get('username'),
            email=data.get('email'),
            nombre=data.get('nombre'),
            rol=data.get('rol', 'usuario')
        )


@dataclass
class Categoria:
    id: int
    nombre: str
    descripcion: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get('id'),
            nombre=data.get('nombre'),
            descripcion=data.get('descripcion')
        )


@dataclass
class Libro:
    id: int
    isbn: str
    titulo: str
    autor: str
    id_categoria: int
    categoria_nombre: Optional[str] = None
    anio_publicacion: Optional[int] = None
    editorial: Optional[str] = None
    cantidad_total: int = 0
    cantidad_disponible: int = 0
    ubicacion: Optional[str] = None
    stock_minimo: int = 5

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get('id'),
            isbn=data.get('isbn'),
            titulo=data.get('titulo'),
            autor=data.get('autor'),
            id_categoria=data.get('id_categoria'),
            categoria_nombre=data.get('categoria_nombre'),
            anio_publicacion=data.get('año_publicacion'),
            editorial=data.get('editorial'),
            cantidad_total=data.get('cantidad_total', 0),
            cantidad_disponible=data.get('cantidad_disponible', 0),
            ubicacion=data.get('ubicacion'),
            stock_minimo=data.get('stock_minimo', 5)
        )


@dataclass
class Movimiento:
    id: int
    id_libro: int
    tipo: str
    cantidad: int
    motivo: Optional[str] = None
    fecha_movimiento: Optional[datetime] = None
    id_usuario: Optional[int] = None