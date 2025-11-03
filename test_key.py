"""
Prueba simple de API Key de OpenAI
"""
from openai import OpenAI

# Tu API key
api_key = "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"

print("🔍 Probando API Key de OpenAI...")
print("=" * 50)

try:
    client = OpenAI(api_key=api_key)
    
    # Prueba simple con GPT
    print("📝 Enviando mensaje de prueba a GPT-3.5-Turbo...")
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": "Di solo 'Hola'"}
        ],
        max_tokens=10
    )
    
    print(f"✅ ¡API KEY FUNCIONA!")
    print(f"📨 Respuesta: {response.choices[0].message.content}")
    print(f"💰 Tokens usados: {response.usage.total_tokens}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("\n🔍 Diagnóstico:")
    
    if "429" in str(e) or "quota" in str(e).lower():
        print("   ⚠️  Tu cuenta NO tiene créditos disponibles")
        print("   💳 Necesitas agregar saldo en: https://platform.openai.com/account/billing")
    elif "401" in str(e) or "invalid" in str(e).lower():
        print("   🔑 La API key no es válida")
    else:
        print(f"   ❓ Error desconocido: {type(e).__name__}")

print("=" * 50)
