// Funciones principales

async function crearCSV() {
    const textarea = document.getElementById('carpetas');
    const carpetas = textarea.value.split('\n').filter(c => c.trim() !== '');
    
    if (carpetas.length === 0) {
        mostrarMensaje('msg1', 'Por favor ingresa al menos una carpeta', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/crear-config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ carpetas: carpetas })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarMensaje('msg1', ` ${data.message}`, 'success');
            document.getElementById('btnProcesar').disabled = false;
        } else {
            mostrarMensaje('msg1', ` Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg1', ` Error de conexión: ${error.message}`, 'error');
    }
}

async function procesar() {
    const btnProcesar = document.getElementById('btnProcesar');
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const statusMsg = document.getElementById('statusMsg');
    
    btnProcesar.disabled = true;
    progressContainer.style.display = 'block';
    progressBar.style.width = '10%';
    progressBar.textContent = '10%';
    statusMsg.textContent = ' Cargando archivos Excel...';
    
    try {
        // Simulación de progreso
        let progress = 10;
        const progressInterval = setInterval(() => {
            if (progress < 90) {
                progress += 5;
                progressBar.style.width = progress + '%';
                progressBar.textContent = progress + '%';
            }
        }, 500);
        
        statusMsg.textContent = ' Convirtiendo Excel a PDF...';
        
        const response = await fetch('/api/procesar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        clearInterval(progressInterval);
        
        const data = await response.json();
        
        if (data.success) {
            progressBar.style.width = '100%';
            progressBar.textContent = '100%';
            statusMsg.textContent = ' Procesamiento completado';
            
            let mensaje = ` ${data.message}\n\n`;
            mensaje += ` Archivos procesados: ${data.archivos_procesados}\n`;
            if (data.modelo_usado) {
                mensaje += ` Modelo usado: ${data.modelo_usado}\n`;
            }
            mensaje += ` Archivo de salida: ${data.archivo_salida}\n`;
            if (data.archivo_excel) {
                mensaje += ` Excel generado: ${data.archivo_excel}\n`;
            }
            mensaje += `\n Vista previa del resultado:\n${data.resultado}`;
            
            mostrarMensaje('msg2', mensaje, 'success');
            
            // Auto-listar archivos después de procesar
            setTimeout(() => {
                listarArchivos();
            }, 1000);
        } else {
            progressBar.style.width = '0%';
            progressBar.textContent = '0%';
            statusMsg.textContent = ' Error en el procesamiento';
            mostrarMensaje('msg2', ` Error: ${data.error}\n\n${data.trace || ''}`, 'error');
        }
    } catch (error) {
        progressBar.style.width = '0%';
        progressBar.textContent = '0%';
        statusMsg.textContent = ' Error de conexión';
        mostrarMensaje('msg2', ` Error de conexión: ${error.message}`, 'error');
    } finally {
        btnProcesar.disabled = false;
    }
}

async function listarArchivos() {
    try {
        const response = await fetch('/api/listar-archivos');
        const data = await response.json();
        
        if (data.success) {
            const listaDiv = document.getElementById('archivosLista');
            
            if (data.archivos.length === 0) {
                listaDiv.innerHTML = '<p style="text-align: center; color: #6c757d; padding: 20px;">No hay archivos procesados aún</p>';
                return;
            }
            
            let html = '';
            data.archivos.forEach(archivo => {
                const fecha = new Date(archivo.fecha).toLocaleString('es-ES');
                const tamano = formatBytes(archivo.tamano);
                
                html += `
                    <div class="archivo-item">
                        <div class="archivo-info">
                            <div class="archivo-nombre"> ${archivo.nombre}</div>
                            <div class="archivo-detalles">
                                 ${fecha} |  ${tamano}
                            </div>
                        </div>
                        <div class="archivo-acciones">
                            <button onclick="descargarArchivo('${archivo.nombre}')"> Descargar</button>
                        </div>
                    </div>
                `;
            });
            
            listaDiv.innerHTML = html;
            mostrarMensaje('msg3', ` ${data.archivos.length} archivo(s) encontrado(s)`, 'success');
        } else {
            mostrarMensaje('msg3', ` Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg3', ` Error: ${error.message}`, 'error');
    }
}

async function descargarArchivo(filename) {
    try {
        window.location.href = `/api/descargar/${filename}`;
    } catch (error) {
        alert('Error al descargar el archivo: ' + error.message);
    }
}

async function unificarTodos() {
    if (!confirm('¿Deseas unificar todos los archivos Excel en uno solo?')) {
        return;
    }
    
    try {
        mostrarMensaje('msg3', ' Unificando archivos...', 'info');
        
        const response = await fetch('/api/unificar-todos', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarMensaje('msg3', 
                ` ${data.message}\n Total registros: ${data.total_registros}\n Archivo: ${data.archivo}`, 
                'success'
            );
            listarArchivos();
        } else {
            mostrarMensaje('msg3', ` Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg3', ` Error: ${error.message}`, 'error');
    }
}

// Editor de Prompt
async function abrirEditorPrompt() {
    const modal = document.getElementById('modalPrompt');
    const editor = document.getElementById('promptEditor');
    
    try {
        const response = await fetch('/api/prompt');
        const data = await response.json();
        editor.value = data.prompt;
        modal.style.display = 'block';
    } catch (error) {
        alert('Error al cargar el prompt: ' + error.message);
    }
}

function cerrarEditorPrompt() {
    document.getElementById('modalPrompt').style.display = 'none';
}

async function guardarPrompt() {
    const editor = document.getElementById('promptEditor');
    const prompt = editor.value;
    
    if (!prompt.trim()) {
        alert('El prompt no puede estar vacío');
        return;
    }
    
    try {
        const response = await fetch('/api/prompt', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ prompt: prompt })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert(' Prompt guardado correctamente');
            cerrarEditorPrompt();
        } else {
            alert(' Error al guardar el prompt');
        }
    } catch (error) {
        alert(' Error: ' + error.message);
    }
}

async function restaurarPromptDefault() {
    if (!confirm('¿Deseas restaurar el prompt por defecto? Se perderán los cambios actuales.')) {
        return;
    }
    
    const promptDefault = `Eres un experto en extracción estructurada de datos financieros y crediticios de Ecuador. 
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

Procesar todos los archivos que te suba ahora y devolver la tabla consolidada completa.`;
    
    document.getElementById('promptEditor').value = promptDefault;
}

// Funciones auxiliares
function mostrarMensaje(id, mensaje, tipo) {
    const msgDiv = document.getElementById(id);
    msgDiv.textContent = mensaje;
    msgDiv.className = `message ${tipo}`;
    msgDiv.style.display = 'block';
}

function formatBytes(bytes, decimals = 2) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

// Cerrar modal al hacer clic fuera de él
window.onclick = function(event) {
    const modal = document.getElementById('modalPrompt');
    if (event.target == modal) {
        cerrarEditorPrompt();
    }
}

// Cargar archivos al iniciar
window.onload = function() {
    // Verificar si hay configuración
    fetch('/api/listar-archivos')
        .then(response => response.json())
        .then(data => {
            if (data.archivos && data.archivos.length > 0) {
                document.getElementById('btnProcesar').disabled = false;
            }
        });
}
