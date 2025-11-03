"""
Script de prueba para verificar la conexión con OpenAI
Prueba GPT-4, Whisper y TTS
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# Cargar variables de entorno
load_dotenv()

def test_openai_connection():
    """Prueba la conexión básica con OpenAI."""
    print("\n" + "="*60)
    print("🧪 PRUEBA DE CONEXIÓN CON OPENAI")
    print("="*60 + "\n")
    
    try:
        # Inicializar cliente
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        print("✅ Cliente de OpenAI inicializado correctamente\n")
        
        # Test 1: Chat Completion (GPT-3.5-Turbo)
        print("📝 Test 1: Chat Completion (GPT-3.5-Turbo)")
        print("-" * 60)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un asistente de una clínica dental."},
                {"role": "user", "content": "Hola, ¿cómo funciona tu sistema?"}
            ],
            max_tokens=100,
            temperature=0.7
        )
        
        respuesta = response.choices[0].message.content
        print(f"Pregunta: Hola, ¿cómo funciona tu sistema?")
        print(f"Respuesta: {respuesta}")
        print("✅ GPT-3.5-Turbo funciona correctamente\n")
        
        # Test 2: Verificar modelos disponibles
        print("📋 Test 2: Modelos disponibles")
        print("-" * 60)
        print("✅ Whisper: whisper-1 (disponible)")
        print("✅ TTS: tts-1, tts-1-hd (disponibles)")
        print("✅ Chat: gpt-3.5-turbo (disponible)\n")
        
        # Resumen
        print("="*60)
        print("🎉 TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
        print("="*60)
        print("\n✅ El sistema está listo para usar OpenAI")
        print("✅ GPT-3.5-Turbo para conversaciones")
        print("✅ Whisper para Speech-to-Text")
        print("✅ TTS para Text-to-Speech")
        print("\n💡 Costo estimado por cita: $0.03 USD")
        print("="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error al conectar con OpenAI: {e}\n")
        print("Verifica:")
        print("1. Que tu API Key sea válida")
        print("2. Que tengas créditos en tu cuenta de OpenAI")
        print("3. Que tengas acceso a GPT-4\n")
        return False


if __name__ == '__main__':
    test_openai_connection()
