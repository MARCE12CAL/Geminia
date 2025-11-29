import google.generativeai as genai

# Configurar API key
GEMINI_API_KEY = "AIzaSyBe_1gW_gPunU-PLSvsYUC0JIDZ7ZOzh74"
genai.configure(api_key=GEMINI_API_KEY)

print("=" * 80)
print("MODELOS DISPONIBLES CON TU API KEY")
print("=" * 80)
print()

try:
    modelos = genai.list_models()
    
    print(f"Total de modelos encontrados: {len(list(modelos))}\n")
    
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f" Modelo: {model.name}")
            print(f"   Nombre para usar: {model.name.replace('models/', '')}")
            print(f"   Métodos soportados: {model.supported_generation_methods}")
            print(f"   Descripción: {model.display_name}")
            print()
    
except Exception as e:
    print(f" Error: {e}")
    print("\nIntentando con método alternativo...")
    
    # Intentar con modelos comunes
    modelos_comunes = [
        'gemini-pro',
        'gemini-1.0-pro',
        'gemini-1.5-pro',
        'gemini-1.5-flash',
        'models/gemini-pro',
        'models/gemini-1.0-pro',
        'models/gemini-1.5-pro',
        'models/gemini-1.5-flash'
    ]
    
    print("\nProbando modelos comunes:")
    for modelo in modelos_comunes:
        try:
            model = genai.GenerativeModel(modelo)
            response = model.generate_content("Hola")
            print(f" {modelo} - FUNCIONA")
        except Exception as e:
            print(f" {modelo} - Error: {str(e)[:50]}")

print()
print("=" * 80)
