import re
from datetime import datetime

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

def validar_isbn(text):
    """ISBN inválido (debe tener 10 o 13 dígitos)"""
    if not text:
        return True
    clean_text = text.replace('-', '').replace(' ', '')
    return len(clean_text) in (10, 13) and clean_text.isdigit()

def validar_numerico(text):
    """Debe ser un número"""
    if not text:
        return True
    return text.isdigit()

def validar_numerico_positivo(text):
    """Debe ser un número positivo"""
    if not text:
        return True
    return text.isdigit() and int(text) > 0

def validar_anio(text):
    """Año inválido (debe estar entre 1000 y el año actual)"""
    if not text:
        return True
    if not text.isdigit():
        return False
    anio = int(text)
    año_actual = datetime.now().year
    return 1000 <= anio <= año_actual