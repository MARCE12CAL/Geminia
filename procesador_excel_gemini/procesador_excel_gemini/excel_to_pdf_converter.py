import os
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as OpenpyxlImage
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import io

def convert_excel_to_pdf(excel_path, pdf_path):
    """
    Convierte un archivo Excel a PDF manteniendo el formato lo más fiel posible
    """
    try:
        # Cargar el workbook
        wb = load_workbook(excel_path, data_only=True)
        
        # Crear PDF
        doc = SimpleDocTemplate(pdf_path, pagesize=A4)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12
        )
        
        # Procesar cada hoja
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Título de la hoja
            elements.append(Paragraph(f"<b>Hoja: {sheet_name}</b>", title_style))
            elements.append(Spacer(1, 0.2*inch))
            
            # Obtener datos de la hoja
            data = []
            for row in ws.iter_rows(values_only=True):
                # Convertir valores None a string vacío y todo a string
                row_data = [str(cell) if cell is not None else '' for cell in row]
                data.append(row_data)
            
            if not data:
                elements.append(Paragraph("<i>Hoja vacía</i>", styles['Normal']))
                elements.append(PageBreak())
                continue
            
            # Crear tabla
            # Ajustar ancho de columnas dinámicamente
            num_cols = len(data[0]) if data else 1
            col_width = 480 / num_cols  # Ancho total disponible dividido entre columnas
            
            # Limitar ancho máximo de columna
            if col_width > 120:
                col_width = 120
            elif col_width < 40:
                col_width = 40
            
            table = Table(data, colWidths=[col_width] * num_cols)
            
            # Estilo de tabla
            table_style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('WORDWRAP', (0, 0), (-1, -1), True),
            ])
            
            table.setStyle(table_style)
            elements.append(table)
            elements.append(PageBreak())
        
        # Construir PDF
        doc.build(elements)
        return True
        
    except Exception as e:
        print(f"Error en conversión Excel->PDF: {str(e)}")
        # Método alternativo más simple si falla el primero
        try:
            return convert_excel_to_pdf_simple(excel_path, pdf_path)
        except:
            raise Exception(f"No se pudo convertir el archivo: {str(e)}")

def convert_excel_to_pdf_simple(excel_path, pdf_path):
    """
    Conversión simple de Excel a PDF (método de respaldo)
    """
    import pandas as pd
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
    from reportlab.lib import colors
    
    # Leer Excel con pandas
    dfs = pd.read_excel(excel_path, sheet_name=None, engine='openpyxl')
    
    doc = SimpleDocTemplate(pdf_path, pagesize=landscape(A4))
    elements = []
    
    for sheet_name, df in dfs.items():
        # Convertir DataFrame a lista de listas
        data = [df.columns.tolist()] + df.fillna('').astype(str).values.tolist()
        
        # Crear tabla
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        elements.append(table)
    
    doc.build(elements)
    return True
