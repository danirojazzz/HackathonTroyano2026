import google.generativeai as genai

# Usa la clave del NUEVO proyecto
genai.configure(api_key="AQ.Ab8RN6Jm2STz6IRTk0BzAYu9JWpinGwVw4jjMfj8ZxdIQw9Lzg")

try:
    # Este es el nombre técnico que suele aparecer en list_models()
    model = genai.GenerativeModel('models/gemini-3-flash-preview')
    response = model.generate_content("Hola")
    print("¡CONECTADO!: ", response.text)
except Exception as e:
    print("Error todavía: ", e)