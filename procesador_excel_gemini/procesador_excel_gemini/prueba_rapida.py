import google.generativeai as genai

print("=" * 80)
print("PRUEBA RÁPIDA DE GEMINI API")
print("=" * 80)
print()

# Configurar API key
GEMINI_API_KEY = "AIzaSyBe_1gW_gPunU-PLSvsYUC0JIDZ7ZOzh74"
genai.configure(api_key=GEMINI_API_KEY)

print(" API Key configurada")
print()

# Lista de modelos a probar
modelos_a_probar = [
    'models/gemini-1.5-flash',
    'models/gemini-1.5-pro',
    'models/gemini-1.0-pro',
    'gemini-1.5-flash',
    'gemini-1.5-pro',
    'gemini-1.0-pro',
    'gemini-pro'
]

print("Probando modelos...\n")

modelo_funcional = None

for nombre_modelo in modelos_a_probar:
    try:
        print(f"Probando: {nombre_modelo}...", end=" ")
        model = genai.GenerativeModel(nombre_modelo)
        response = model.generate_content("Responde solo con: OK")
        
        if response and response.text:
            print(f" FUNCIONA")
            print(f"   Respuesta: {response.text.strip()}")
            if not modelo_funcional:
                modelo_funcional = nombre_modelo
                print(f"    ESTE MODELO SERÁ USADO POR DEFECTO")
            print()
    except Exception as e:
        print(f" Error")
        print(f"   Detalle: {str(e)[:80]}")
        print()

print("=" * 80)
if modelo_funcional:
    print(f" RESULTADO: Modelo funcional encontrado: {modelo_funcional}")
    print("   El sistema está listo para procesar archivos.")
else:
    print(" RESULTADO: No se encontró ningún modelo funcional")
    print("   Verifica tu API key y conexión a Internet.")
print("=" * 80)
