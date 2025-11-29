#  Procesador Excel Ultra - Gemini AI

Sistema avanzado de procesamiento de archivos Excel usando Gemini AI para extracción estructurada de datos financieros y crediticios.

##  Características

-  Conversión automática de Excel a PDF
-  Procesamiento con Gemini AI (gemini-1.5-pro)
-  Extracción de más de 100 campos de datos
-  Procesamiento por lotes de múltiples carpetas
-  Editor de prompts personalizable
-  Unificación de resultados en un solo archivo Excel
-  Interfaz web moderna y profesional

##  Requisitos Previos

- Python 3.8 o superior
- Conexión a Internet (para Gemini API)
- Clave API de Google Gemini

##  Instalación

### Opción 1: Instalación Automática (Windows)

1. Descomprime el archivo ZIP
2. Haz doble clic en `INSTALAR.bat`
3. Espera a que se instalen todas las dependencias

### Opción 2: Instalación Manual

```bash
# 1. Descomprimir el ZIP
unzip procesador_excel_gemini.zip
cd procesador_excel_gemini

# 2. Crear entorno virtual (recomendado)
py -m venv venv

# 3. Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt
```

##  Ejecución

### Opción 1: Ejecución Automática (Windows)

Haz doble clic en `EJECUTAR.bat`

### Opción 2: Ejecución Manual

```bash
# Activar entorno virtual primero (si lo creaste)
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Ejecutar la aplicación
py app.py
```

La aplicación se ejecutará en: **http://localhost:5001**

##  Cómo Usar

### Paso 1: Configurar Carpetas

1. En la sección "Configurar Carpetas", ingresa las rutas completas de las carpetas que contienen tus archivos Excel
2. Una ruta por línea
3. Ejemplo:
   ```
   C:\Documentos\Creditos2024
   C:\Documentos\Creditos2025
   D:\Backup\Excel
   ```
4. Haz clic en " Crear Configuración"

### Paso 2: Procesar Archivos

1. Una vez creada la configuración, el botón " Iniciar Procesamiento" se habilitará
2. Haz clic para comenzar el procesamiento
3. El sistema:
   - Buscará todos los archivos Excel en las carpetas configuradas
   - Los convertirá automáticamente a PDF
   - Los enviará a Gemini AI para procesamiento
   - Generará archivos de resultado en formato texto y Excel

### Paso 3: Descargar Resultados

1. Haz clic en " Ver Archivos" para listar todos los archivos procesados
2. Descarga los archivos individuales con el botón " Descargar"
3. Usa " Unificar Todos" para combinar todos los archivos Excel en uno solo

##  Personalización del Prompt

1. Haz clic en " Editar Prompt" en la esquina superior derecha
2. Modifica el prompt según tus necesidades
3. Guarda los cambios con " Guardar Prompt"
4. Restaura el prompt por defecto con " Restaurar Default"

##  Configuración de API Key

La clave API de Gemini está incluida en el archivo `app.py`:

```python
GEMINI_API_KEY = "AIzaSyBe_1gW_gPunU-PLSvsYUC0JIDZ7ZOzh74"
```

**IMPORTANTE:** Esta es una clave de ejemplo. Para producción, considera:
- Usar variables de entorno
- Crear un archivo `.env` separado
- Usar servicios de gestión de secretos

### Cambiar la API Key

Edita el archivo `app.py` y modifica la línea:

```python
GEMINI_API_KEY = "TU_NUEVA_CLAVE_AQUI"
```

##  Estructura del Proyecto

```
procesador_excel_gemini/
├── app.py                      # Aplicación Flask principal
├── excel_to_pdf_converter.py  # Módulo de conversión Excel->PDF
├── requirements.txt            # Dependencias Python
├── current_prompt.txt          # Prompt actual (generado automáticamente)
├── config.json                 # Configuración de carpetas (generado)
├── templates/
│   └── index.html             # Template HTML principal
├── static/
│   ├── style.css              # Estilos CSS
│   └── script.js              # JavaScript del frontend
├── uploads/                    # Carpeta temporal (creada automáticamente)
├── outputs/                    # Archivos procesados (creada automáticamente)
└── temp_pdfs/                  # PDFs temporales (creada automáticamente)
```

##  Campos Extraídos

El sistema extrae más de 40 campos estructurados:

- Información del cliente (nombre, RUC, cédula)
- Datos del representante legal y cónyuge
- Información crediticia (score, calificación, garantías)
- Estado de cuenta (documentado, por vencer, vencida)
- Información bancaria
- Documentos adjuntos
- Función judicial
- Observaciones y aprobaciones

##  Notas Importantes

1. **Formato de Archivos**: Solo procesa archivos Excel (.xlsx, .xls)
2. **Conversión a PDF**: La conversión es automática e interna
3. **Límite de Tamaño**: Archivos hasta 100MB
4. **Conexión Internet**: Requerida para usar Gemini API
5. **Archivos Temporales**: Se limpian automáticamente después del procesamiento

##  Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Error: "API Key inválida"
Verifica que la API Key en `app.py` sea correcta

### Error: "No se pueden convertir archivos Excel"
Asegúrate de tener instalado `openpyxl` y `reportlab`:
```bash
pip install openpyxl reportlab
```

### Puerto 5000 ocupado
Edita `app.py` y cambia el puerto:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

## Rendimiento

- Procesamiento típico: 2-5 segundos por archivo
- Conversión Excel->PDF: ~1 segundo por archivo
- Análisis con Gemini: ~3-10 segundos dependiendo del tamaño

##  Seguridad

- No almacena archivos permanentemente
- Limpia archivos temporales después del procesamiento
- API Key debe protegerse en producción
- Usa HTTPS en producción

##  Licencia

Uso interno para EMPROSERVIS Cia. Ltda.

##  Soporte

Para problemas o sugerencias, contacta al equipo de desarrollo.

##  Actualización

Para actualizar la aplicación:

```bash
git pull origin main
pip install -r requirements.txt --upgrade
```

---

**Versión:** 1.0.0  
**Fecha:** Noviembre 2024  
**Desarrollado para:** EMPROSERVIS Cia. Ltda.
