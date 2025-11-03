"""
Script de Verificación del Entorno
Verifica que todas las dependencias y configuraciones estén correctas.
"""

import sys
import subprocess
from pathlib import Path

def verificar_python():
    """Verifica la versión de Python."""
    print("\n🐍 Verificando Python...")
    version = sys.version_info
    print(f"   Versión: Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("   ❌ Se requiere Python 3.8 o superior")
        return False
    
    print("   ✅ Versión de Python correcta")
    return True


def verificar_dependencias():
    """Verifica que todas las dependencias estén instaladas."""
    print("\n📦 Verificando dependencias...")
    
    dependencias = [
        ('openai', 'OpenAI'),
        ('sounddevice', 'SoundDevice'),
        ('scipy', 'SciPy'),
        ('numpy', 'NumPy'),
        ('dotenv', 'Python-dotenv'),
        ('colorama', 'Colorama'),
        ('dateutil', 'Python-dateutil'),
    ]
    
    todas_instaladas = True
    
    for modulo, nombre in dependencias:
        try:
            __import__(modulo)
            print(f"   ✅ {nombre}")
        except ImportError:
            print(f"   ❌ {nombre} - NO INSTALADO")
            todas_instaladas = False
    
    return todas_instaladas


def verificar_estructura():
    """Verifica que la estructura de carpetas exista."""
    print("\n📁 Verificando estructura de carpetas...")
    
    base_dir = Path(__file__).parent
    carpetas = [
        'data',
        'backups',
        'logs',
        'modules',
        'interface',
        'docs'
    ]
    
    todas_existen = True
    
    for carpeta in carpetas:
        ruta = base_dir / carpeta
        if ruta.exists():
            print(f"   ✅ {carpeta}/")
        else:
            print(f"   ❌ {carpeta}/ - NO EXISTE")
            todas_existen = False
    
    return todas_existen


def verificar_archivos():
    """Verifica que los archivos necesarios existan."""
    print("\n📄 Verificando archivos de configuración...")
    
    base_dir = Path(__file__).parent
    archivos = [
        '.env',
        'requirements.txt',
        'data/citas.json',
        'data/pacientes.json',
        'data/configuracion.json',
        'data/contadores.json',
    ]
    
    todos_existen = True
    
    for archivo in archivos:
        ruta = base_dir / archivo
        if ruta.exists():
            print(f"   ✅ {archivo}")
        else:
            print(f"   ❌ {archivo} - NO EXISTE")
            todos_existen = False
    
    return todos_existen


def verificar_openai():
    """Verifica la configuración de OpenAI."""
    print("\n🤖 Verificando configuración de OpenAI...")
    
    try:
        from dotenv import load_dotenv
        import os
        
        load_dotenv()
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            print("   ❌ OPENAI_API_KEY no configurada en .env")
            return False
        
        if not api_key.startswith('sk-'):
            print("   ⚠️ OPENAI_API_KEY parece inválida (debe empezar con 'sk-')")
            return False
        
        print(f"   ✅ API Key configurada (primeros chars: {api_key[:10]}...)")
        return True
        
    except Exception as e:
        print(f"   ❌ Error al verificar OpenAI: {e}")
        return False


def verificar_audio():
    """Verifica que el sistema de audio funcione."""
    print("\n🎤 Verificando sistema de audio...")
    
    try:
        import sounddevice as sd
        
        # Listar dispositivos de audio
        dispositivos = sd.query_devices()
        
        # Verificar dispositivo de entrada (micrófono)
        entrada = sd.default.device[0]
        if entrada is None:
            print("   ❌ No se detectó micrófono")
            return False
        
        # Verificar dispositivo de salida (altavoces)
        salida = sd.default.device[1]
        if salida is None:
            print("   ❌ No se detectaron altavoces")
            return False
        
        print(f"   ✅ Micrófono: {dispositivos[entrada]['name']}")
        print(f"   ✅ Altavoces: {dispositivos[salida]['name']}")
        return True
        
    except Exception as e:
        print(f"   ⚠️ Error al verificar audio: {e}")
        return False


def main():
    """Ejecuta todas las verificaciones."""
    print("="*60)
    print("🔍 VERIFICACIÓN DEL ENTORNO")
    print("   Sistema de Citas Dental con IA")
    print("="*60)
    
    resultados = {
        'Python': verificar_python(),
        'Dependencias': verificar_dependencias(),
        'Estructura': verificar_estructura(),
        'Archivos': verificar_archivos(),
        'OpenAI': verificar_openai(),
        'Audio': verificar_audio(),
    }
    
    print("\n" + "="*60)
    print("📊 RESUMEN DE VERIFICACIÓN")
    print("="*60)
    
    for nombre, resultado in resultados.items():
        estado = "✅ OK" if resultado else "❌ FALLO"
        print(f"   {nombre:20} {estado}")
    
    todas_ok = all(resultados.values())
    
    print("="*60)
    if todas_ok:
        print("🎉 ¡Entorno configurado correctamente!")
        print("   Puedes continuar con el desarrollo.")
    else:
        print("⚠️  Hay problemas con la configuración.")
        print("   Por favor, revisa los errores anteriores.")
    print("="*60 + "\n")
    
    return todas_ok


if __name__ == '__main__':
    exito = main()
    sys.exit(0 if exito else 1)
