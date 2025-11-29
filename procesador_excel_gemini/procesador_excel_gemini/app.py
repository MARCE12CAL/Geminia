import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import google.generativeai as genai
from pathlib import Path
import pandas as pd
from datetime import datetime
import traceback
from excel_to_pdf_converter import convert_excel_to_pdf
import shutil
import base64
from PyPDF2 import PdfReader

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['TEMP_FOLDER'] = 'temp_pdfs'

# Crear carpetas necesarias
for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER'], app.config['TEMP_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# Configuración de Gemini
GEMINI_API_KEY = "AIzaSyDlbtCb0VTLJlApmD_GnBZt_sGufLUZ0HE"
genai.configure(api_key=GEMINI_API_KEY)

# Prompt por defecto
DEFAULT_PROMPT = """Eres un experto en extracción estructurada de datos financieros y crediticios de Ecuador. 
Te voy a subir varios archivos Excel (.xlsx) que son informes de aprobación de crédito de la empresa EMPROSERVIS (modelo estándar de comité de crédito).

Tu tarea es leer TODOS los archivos que te suba, analizar cada celda, y devolverme UN SOLO ARCHIVO Excel consolidado (formato tabla markdown que pueda copiar-pegar directamente a Excel) con UNA FILA por cada informe y las siguientes columnas EXACTAS (en este orden y con estos nombres exactos):

ARCHIVO_ORIGEN
NOMBRE_EMPRESA (o nombre persona si es natural)
NOMBRE_REP_LEGAL (o el titular si es persona natural)
RUC_EMPRESA (dejar vacío si es persona natural)
CI_TITULAR (cédula del representante legal o del titular persona natural)
CI_CONYUGUE
CI_GARANTE
EDAD (del titular o representante)
ESTADO_CIVIL
CALIFICACION (A, B, C o vacío)
SCORE_TITULAR (incluir comentario breve entre paréntesis: ej. "986 (319K al día)")
SCORE_CONYUGUE (o score garante/esposa si aplica)
GARANTIA (ej. PAGARE, PAGARÉ + FIANZA, etc.)
FIRMA_CON (quién firma el pagaré: Presidente, Cónyuge, Mamá, Solo, etc. Texto exacto)
CON_CONYUGUE (SÍ/NO)
GARANTE (nombre completo del garante si existe)
VENDEDOR
CIUDAD
CUPO (cupo aprobado o asignado, si dice "NO SUJETO DE CRÉDITO" poner 0)
COTIZACION (número de cotización, ej. 2025-10067)
TOTAL_COTIZACION (valor total de la cotización actual)
RIESGO_TOTAL (riesgo total después de la cotización)
DOCUMENTADO
POR_VENCER
VENCIDA
TOTAL_ESTADO_CUENTA
CLIENTE_DESDE (fecha excel numérica más antigua encontrada)
CANTIDAD_COMPRAS
TOTAL_COMPRAS (histórico total compras)
BANCO (todos los bancos que aparecen separados por " + ")
TIPO_CUENTA
CUENTA (números de cuenta separados por " + " si hay varias)
COPIA_PAGOS_PREDIALES (SÍ/No + comentario breve: año, a nombre de quién y avalúo si aparece)
IMPUESTO_PREDIAL (año que aparece)
MATRICULA_VEHICULO (SÍ/No + detalle breve)
CONTRATO_PROV (SÍ/No)
FUNCION_JUDICIAL_TITULAR (resumen breve, ej. "NO REGISTRA" o "Cobro pagaré vigente")
FUNCION_JUDICIAL_EMPRESA (resumen breve)
FUNCION_JUDICIAL_CONYUGUE (resumen breve)
OBSERVACION_CREDITO (texto exacto de la celda "OBSERVACION CREDITO :" si existe)
OBSERVACION (texto exacto de cualquier otra observación importante)
APROBADO_POR (nombres de quienes firman al final o "FIRMADO" si firman pero no niegan)
NEGADO_POR (si explícitamente dice que se niega el crédito)
CARPETA_COMPLETA (COMPLETO CARPETA OK o similar)
COMENTARIO_PROVEEDOR (resumen de referencias de otros proveedores: nombre + cupo + comentario)
IESS (valor deuda o 0 o N/T)
SRI (valor deuda o 0 o "DEBE $xxx")
ANIO_RUC (año de constitución o año RUC persona natural)

REGLAS OBLIGATORIAS:
1. Nunca inventes información. Si no aparece en el documento, deja la celda vacía.
2. Si hay varios valores (ej. varios bancos), sepáralos con " + ".
3. Conserva exactamente los textos importantes entre comillas o paréntesis cuando sea descriptivo.
4. Si el cliente fue RECHAZADO o declarado "NO SUJETO DE CRÉDITO", pon 0 en CUPO y escribe claramente en OBSERVACION.
5. La primera fila debe ser el encabezado exacto (sin número de fila).
6. Devuelve la tabla en formato markdown perfecto (con | y líneas separadoras) para que pueda copiar-pegar directamente a Excel.
7. Al final del mensaje pon: "Listo. 100 % fiel a los documentos. X archivos procesados."

Procesar todos los archivos que te suba ahora y devolver la tabla consolidada completa."""

# Guardar prompt en archivo
def save_prompt(prompt_text):
    with open('current_prompt.txt', 'w', encoding='utf-8') as f:
        f.write(prompt_text)

def load_prompt():
    if os.path.exists('current_prompt.txt'):
        with open('current_prompt.txt', 'r', encoding='utf-8') as f:
            return f.read()
    return DEFAULT_PROMPT

# Inicializar prompt
save_prompt(DEFAULT_PROMPT)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/prompt', methods=['GET', 'POST'])
def manage_prompt():
    if request.method == 'GET':
        return jsonify({'prompt': load_prompt()})
    else:
        data = request.json
        save_prompt(data.get('prompt', DEFAULT_PROMPT))
        return jsonify({'success': True, 'message': 'Prompt actualizado correctamente'})

@app.route('/api/crear-config', methods=['POST'])
def crear_config():
    try:
        data = request.json
        carpetas = data.get('carpetas', [])
        
        config = {
            'carpetas': carpetas,
            'fecha_creacion': datetime.now().isoformat(),
            'archivos_encontrados': []
        }
        
        # Buscar archivos Excel en las carpetas
        for carpeta in carpetas:
            if os.path.exists(carpeta):
                for root, dirs, files in os.walk(carpeta):
                    for file in files:
                        if file.endswith(('.xlsx', '.xls')):
                            config['archivos_encontrados'].append(os.path.join(root, file))
        
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True, 
            'message': f'Configuración creada. {len(config["archivos_encontrados"])} archivos Excel encontrados.',
            'archivos': len(config['archivos_encontrados'])
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/procesar', methods=['POST'])
def procesar_archivos():
    try:
        # Leer configuración
        if not os.path.exists('config.json'):
            return jsonify({'success': False, 'error': 'No hay configuración. Crea una primero.'}), 400
        
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        archivos_excel = config.get('archivos_encontrados', [])
        
        if not archivos_excel:
            return jsonify({'success': False, 'error': 'No se encontraron archivos Excel'}), 400
        
        # Limpiar carpeta temporal
        if os.path.exists(app.config['TEMP_FOLDER']):
            shutil.rmtree(app.config['TEMP_FOLDER'])
        os.makedirs(app.config['TEMP_FOLDER'], exist_ok=True)
        
        # Convertir Excel a PDF
        archivos_pdf = []
        for i, excel_file in enumerate(archivos_excel):
            try:
                pdf_path = os.path.join(app.config['TEMP_FOLDER'], f'documento_{i+1}.pdf')
                convert_excel_to_pdf(excel_file, pdf_path)
                archivos_pdf.append({
                    'pdf': pdf_path,
                    'excel': excel_file
                })
            except Exception as e:
                print(f"Error convirtiendo {excel_file}: {str(e)}")
                continue
        
        if not archivos_pdf:
            return jsonify({'success': False, 'error': 'No se pudieron convertir archivos a PDF'}), 400
        
        # Extraer texto de los PDFs
        textos_archivos = []
        for archivo in archivos_pdf:
            try:
                reader = PdfReader(archivo['pdf'])
                texto_completo = f"\n\n{'='*80}\nARCHIVO: {os.path.basename(archivo['excel'])}\n{'='*80}\n\n"
                
                for i, page in enumerate(reader.pages):
                    texto_pagina = page.extract_text()
                    texto_completo += f"\n--- Página {i+1} ---\n{texto_pagina}\n"
                
                textos_archivos.append(texto_completo)
            except Exception as e:
                print(f"Error extrayendo texto de {archivo['pdf']}: {str(e)}")
                textos_archivos.append(f"\n\n[Error al leer archivo: {os.path.basename(archivo['excel'])}]\n\n")
        
        # Obtener prompt actual
        prompt = load_prompt()
        
        # Intentar con diferentes modelos disponibles
        modelos_disponibles = [
            'gemini-1.5-flash',      # Modelo principal - rápido y eficiente
            'gemini-1.5-pro',        # Más potente si flash falla
            'gemini-2.0-flash-exp'   # Experimental como último recurso
        ]
        
        model = None
        modelo_usado = None
        
        for nombre_modelo in modelos_disponibles:
            try:
                model = genai.GenerativeModel(nombre_modelo)
                # Probar con un texto simple
                test_response = model.generate_content("test")
                modelo_usado = nombre_modelo
                print(f"✓ Usando modelo: {nombre_modelo}")
                break
            except Exception as e:
                print(f"✗ Modelo {nombre_modelo} no disponible: {str(e)[:50]}")
                continue
        
        if not model:
            return jsonify({
                'success': False,
                'error': 'No se encontró ningún modelo Gemini disponible. Verifica tu API key.'
            }), 500
        
        # Combinar todo el texto
        texto_completo = "\n\n".join(textos_archivos)
        
        # Dividir en lotes si es muy largo (límite de tokens del modelo)
        max_chars = 20000  # Límite conservador para evitar errores
        
        if len(texto_completo) > max_chars:
            # Procesar por lotes
            print(f"⚠ Texto muy largo ({len(texto_completo)} chars), procesando por lotes...")
            response_text = ""
            num_archivos_por_lote = max(1, len(archivos_pdf) // 3)
            
            for i in range(0, len(textos_archivos), num_archivos_por_lote):
                lote = textos_archivos[i:i+num_archivos_por_lote]
                texto_lote = "\n\n".join(lote)
                
                contenido = f"{prompt}\n\n{texto_lote}"
                
                try:
                    print(f"Procesando lote {i // num_archivos_por_lote + 1}...")
                    response = model.generate_content(contenido)
                    response_text += response.text + "\n\n"
                except Exception as e:
                    print(f"Error procesando lote {i}: {str(e)}")
                    response_text += f"\n\n[Error procesando lote {i}: {str(e)}]\n\n"
        else:
            # Procesar todo junto
            contenido = f"{prompt}\n\n{texto_completo}"
            
            try:
                print(f"Procesando {len(archivos_pdf)} archivos con modelo {modelo_usado}...")
                response = model.generate_content(contenido)
                response_text = response.text
            except Exception as e:
                return jsonify({
                    'success': False, 
                    'error': f'Error al procesar con Gemini ({modelo_usado}): {str(e)}',
                    'trace': traceback.format_exc()
                }), 500
        
        # Guardar respuesta
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(app.config['OUTPUT_FOLDER'], f'resultado_{timestamp}.txt')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response_text)
        
        # Intentar extraer tabla markdown y convertir a Excel
        excel_file = None
        try:
            # Buscar tabla markdown en la respuesta
            lines = response_text.split('\n')
            table_lines = [line for line in lines if '|' in line]
            
            if table_lines:
                # Convertir a DataFrame
                rows = []
                headers = None
                for line in table_lines:
                    if '---' in line:
                        continue
                    cells = [cell.strip() for cell in line.split('|')[1:-1]]
                    if headers is None:
                        headers = cells
                    else:
                        rows.append(cells)
                
                if headers and rows:
                    df = pd.DataFrame(rows, columns=headers)
                    excel_file = os.path.join(app.config['OUTPUT_FOLDER'], f'resultado_{timestamp}.xlsx')
                    df.to_excel(excel_file, index=False, engine='openpyxl')
        except Exception as e:
            print(f"Error creando Excel: {str(e)}")
        
        return jsonify({
            'success': True,
            'message': f'{len(archivos_pdf)} archivos procesados correctamente con {modelo_usado}',
            'archivos_procesados': len(archivos_pdf),
            'modelo_usado': modelo_usado,
            'resultado': response_text[:500] + '...' if len(response_text) > 500 else response_text,
            'archivo_salida': os.path.basename(output_file),
            'archivo_excel': os.path.basename(excel_file) if excel_file else None
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500

@app.route('/api/listar-archivos', methods=['GET'])
def listar_archivos():
    try:
        archivos = []
        for file in os.listdir(app.config['OUTPUT_FOLDER']):
            file_path = os.path.join(app.config['OUTPUT_FOLDER'], file)
            archivos.append({
                'nombre': file,
                'tamano': os.path.getsize(file_path),
                'fecha': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
            })
        
        return jsonify({'success': True, 'archivos': archivos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/descargar/<filename>')
def descargar_archivo(filename):
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

@app.route('/api/unificar-todos', methods=['POST'])
def unificar_todos():
    try:
        archivos_excel = [f for f in os.listdir(app.config['OUTPUT_FOLDER']) if f.endswith('.xlsx')]
        
        if not archivos_excel:
            return jsonify({'success': False, 'error': 'No hay archivos Excel para unificar'}), 400
        
        # Unificar todos los Excel
        dfs = []
        for file in archivos_excel:
            file_path = os.path.join(app.config['OUTPUT_FOLDER'], file)
            df = pd.read_excel(file_path)
            dfs.append(df)
        
        df_unificado = pd.concat(dfs, ignore_index=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(app.config['OUTPUT_FOLDER'], f'UNIFICADO_{timestamp}.xlsx')
        df_unificado.to_excel(output_file, index=False, engine='openpyxl')
        
        return jsonify({
            'success': True,
            'message': f'{len(archivos_excel)} archivos unificados',
            'archivo': os.path.basename(output_file),
            'total_registros': len(df_unificado)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)