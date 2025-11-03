"""
Script de prueba para Groq (GRATIS)
"""
from groq import Groq

print("=" * 60)
print("🚀 PRUEBA DE GROQ - API GRATUITA")
print("=" * 60)
print()
print("📋 Instrucciones:")
print("1. Ve a: https://console.groq.com/")
print("2. Crea una cuenta GRATIS")
print("3. Ve a 'API Keys': https://console.groq.com/keys")
print("4. Crea una nueva key (empieza con gsk_...)")
print("5. Pégala cuando te la pida")
print()
print("=" * 60)
print()

api_key = input("🔑 Pega tu GROQ API Key: ").strip()

if not api_key:
    print("❌ No ingresaste ninguna key")
    exit(1)

if not api_key.startswith("gsk_"):
    print("⚠️ La key de Groq debe empezar con 'gsk_'")
    print(f"   Tu key empieza con: {api_key[:10]}...")
    continuar = input("\n¿Continuar de todas formas? (s/n): ").lower()
    if continuar != 's':
        exit(1)

print("\n🧪 Probando conexión con Groq...")
print("-" * 60)

try:
    client = Groq(api_key=api_key)
    
    # Hacer una consulta simple
    print("📤 Enviando mensaje de prueba...")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Modelo gratis y potente (actualizado 2024)
        messages=[
            {
                "role": "system",
                "content": "Eres un asistente útil. Responde en español."
            },
            {
                "role": "user",
                "content": "Di 'Hola' en una frase corta y amigable"
            }
        ],
        temperature=0.7,
        max_tokens=50
    )
    
    respuesta = response.choices[0].message.content
    tokens = response.usage.total_tokens
    
    print("=" * 60)
    print("✅ ¡GROQ FUNCIONA PERFECTAMENTE!")
    print("=" * 60)
    print(f"🤖 Respuesta: {respuesta}")
    print(f"🎯 Tokens usados: {tokens}")
    print(f"💰 Costo: $0.00 (GRATIS)")
    print(f"🚀 Modelo: llama-3.3-70b-versatile")
    print()
    print("=" * 60)
    print("📊 GROQ vs OpenAI:")
    print("=" * 60)
    print("Groq:")
    print("  ✅ Completamente GRATIS")
    print("  ✅ Hasta 14,400 requests/día")
    print("  ✅ 10x más rápido que OpenAI")
    print("  ✅ Modelos: Llama 3.1, Mixtral, Gemma")
    print()
    print("OpenAI:")
    print("  ❌ Requiere pago ($5+ USD)")
    print("  ✅ Mejor calidad en tareas complejas")
    print("  ✅ Soporte de voz (TTS/STT)")
    print()
    print("=" * 60)
    print("💡 RECOMENDACIÓN:")
    print("   Usa Groq para PRUEBAS y desarrollo")
    print("   Usa OpenAI para producción con voz")
    print("=" * 60)
    
    # Guardar key para uso futuro
    guardar = input("\n¿Guardar esta key en keys.env? (s/n): ").lower()
    if guardar == 's':
        with open('keys.env', 'r') as f:
            contenido = f.read()
        
        # Actualizar GROQ_API_KEY
        lineas = contenido.split('\n')
        nuevas_lineas = []
        for linea in lineas:
            if linea.startswith('GROQ_API_KEY='):
                nuevas_lineas.append(f'GROQ_API_KEY={api_key}')
            elif linea.startswith('USE_GROQ='):
                nuevas_lineas.append('USE_GROQ=true')
            else:
                nuevas_lineas.append(linea)
        
        with open('keys.env', 'w') as f:
            f.write('\n'.join(nuevas_lineas))
        
        print("✅ Key guardada en keys.env")
        print("✅ USE_GROQ activado")
        print("\n🚀 Ahora puedes ejecutar el sistema con Groq!")
    
except Exception as e:
    print("=" * 60)
    print("❌ ERROR")
    print("=" * 60)
    print(f"Error: {e}")
    print()
    
    if "401" in str(e) or "authentication" in str(e).lower():
        print("🔍 Diagnóstico: API Key inválida")
        print("   Verifica que copiaste la key completa")
    elif "429" in str(e) or "rate" in str(e).lower():
        print("🔍 Diagnóstico: Límite de requests excedido")
        print("   Espera unos minutos e intenta de nuevo")
    else:
        print("🔍 Diagnóstico: Error desconocido")
        print("   Verifica tu conexión a internet")
    
    print("=" * 60)

print("\n👋 ¡Gracias por probar Groq!")
