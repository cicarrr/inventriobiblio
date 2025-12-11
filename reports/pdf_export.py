from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from database import db_manager


def exportar_libros_pdf(filename="reporte_libros.pdf"):
    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT l.titulo, l.autor, l.isbn, c.nombre as categoria,
                   l.cantidad_disponible, l.cantidad_total, l.stock_minimo
            FROM libros l
            LEFT JOIN categorias c ON l.id_categoria = c.id
        ''')
        libros = cursor.fetchall()

    # Crear documento
    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(letter),
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    elements = []
    styles = getSampleStyleSheet()

    # Título
    elements.append(Paragraph("Reporte de Libros - Biblioteca Pública", styles['Title']))

    # Crear tabla
    data = [['Título', 'Autor', 'ISBN', 'Categoría', 'Disponible', 'Total', 'Stock Mín']]

    for libro in libros:
        data.append([
            libro['titulo'],
            libro['autor'],
            libro['isbn'],
            libro['categoria'],
            str(libro['cantidad_disponible']),
            str(libro['cantidad_total']),
            str(libro['stock_minimo'])
        ])

    table = Table(data, colWidths=[2 * 72, 1.5 * 72, 1 * 72, 1 * 72, 0.8 * 72, 0.6 * 72, 0.8 * 72])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elements.append(table)

    # Generar PDF
    doc.build(elements)
    return filename