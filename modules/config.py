"""
Módulo de Configuración del Sistema
Carga y valida variables de entorno y configuraciones del sistema.
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# Cargar variables de entorno desde keys.env
load_dotenv('keys.env')

class Config:
    """
    Clase de configuración centralizada del sistema.
    Maneja todas las variables de entorno y configuraciones.
    """
    
    # Rutas base del proyecto
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / os.getenv('DATA_DIR', './data')
    BACKUP_DIR = BASE_DIR / os.getenv('BACKUP_DIR', './backups')
    LOG_DIR = BASE_DIR / os.getenv('LOG_DIR', './logs')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '500'))
    
    # Groq Configuration (GRATIS - alternativa a OpenAI)
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    USE_GROQ = os.getenv('USE_GROQ', 'false').lower() == 'true'
    
    # Google Gemini Configuration (GRATIS - Google AI Studio)
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    USE_GOOGLE = os.getenv('USE_GOOGLE', 'false').lower() == 'true'
    
    # OpenAI Voice Configuration
    OPENAI_TTS_MODEL = os.getenv('OPENAI_TTS_MODEL', 'tts-1')
    OPENAI_TTS_VOICE = os.getenv('OPENAI_TTS_VOICE', 'nova')
    OPENAI_WHISPER_MODEL = os.getenv('OPENAI_WHISPER_MODEL', 'whisper-1')
    
    # Audio Configuration
    AUDIO_SAMPLE_RATE = int(os.getenv('AUDIO_SAMPLE_RATE', '44100'))
    AUDIO_CHANNELS = int(os.getenv('AUDIO_CHANNELS', '1'))
    AUDIO_DURATION = int(os.getenv('AUDIO_DURATION', '10'))
    
    # Application Configuration
    APP_ENV = os.getenv('APP_ENV', 'development')
    DEBUG_MODE = os.getenv('DEBUG_MODE', 'true').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Regional Configuration
    TIMEZONE = os.getenv('TIMEZONE', 'America/Mexico_City')
    LANGUAGE = os.getenv('LANGUAGE', 'es')
    
    # Archivos de datos
    CITAS_FILE = DATA_DIR / 'citas.json'
    PACIENTES_FILE = DATA_DIR / 'pacientes.json'
    CONFIG_FILE = DATA_DIR / 'configuracion.json'
    CONTADORES_FILE = DATA_DIR / 'contadores.json'
    
    @classmethod
    def validar_configuracion(cls) -> bool:
        """
        Valida que todas las configuraciones requeridas estén presentes.
        
        Returns:
            bool: True si la configuración es válida, False en caso contrario.
        """
        errores = []
        
        # Validar API Key
        if not cls.OPENAI_API_KEY:
            errores.append("❌ OPENAI_API_KEY no está configurada")
        elif not cls.OPENAI_API_KEY.startswith('sk-'):
            errores.append("❌ OPENAI_API_KEY parece inválida (debe empezar con 'sk-')")
        
        # Validar directorios
        for directorio, nombre in [
            (cls.DATA_DIR, 'DATA_DIR'),
            (cls.BACKUP_DIR, 'BACKUP_DIR'),
            (cls.LOG_DIR, 'LOG_DIR')
        ]:
            if not directorio.exists():
                errores.append(f"⚠️ Directorio {nombre} no existe: {directorio}")
        
        # Validar archivos de datos
        for archivo, nombre in [
            (cls.CITAS_FILE, 'citas.json'),
            (cls.PACIENTES_FILE, 'pacientes.json'),
            (cls.CONFIG_FILE, 'configuracion.json'),
            (cls.CONTADORES_FILE, 'contadores.json')
        ]:
            if not archivo.exists():
                errores.append(f"⚠️ Archivo {nombre} no existe: {archivo}")
        
        if errores:
            print("\n🔴 ERRORES DE CONFIGURACIÓN:")
            for error in errores:
                print(f"  {error}")
            return False
        
        print("\n✅ Configuración validada correctamente")
        return True
    
    @classmethod
    def cargar_configuracion_sistema(cls) -> Dict[str, Any]:
        """
        Carga la configuración del sistema desde configuracion.json
        
        Returns:
            Dict: Configuración del sistema
        """
        try:
            with open(cls.CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ Archivo de configuración no encontrado: {cls.CONFIG_FILE}")
            return {}
        except json.JSONDecodeError as e:
            print(f"❌ Error al leer configuración: {e}")
            return {}
    
    @classmethod
    def mostrar_configuracion(cls):
        """Muestra la configuración actual del sistema."""
        print("\n" + "="*60)
        print("🔧 CONFIGURACIÓN DEL SISTEMA")
        print("="*60)
        print(f"Entorno: {cls.APP_ENV}")
        print(f"Debug: {cls.DEBUG_MODE}")
        print(f"Nivel de Log: {cls.LOG_LEVEL}")
        print(f"\n📂 RUTAS:")
        print(f"  - Datos: {cls.DATA_DIR}")
        print(f"  - Backups: {cls.BACKUP_DIR}")
        print(f"  - Logs: {cls.LOG_DIR}")
        print(f"\n🤖 OPENAI:")
        print(f"  - Modelo: {cls.OPENAI_MODEL}")
        print(f"  - API Key: {'✅ Configurada' if cls.OPENAI_API_KEY else '❌ No configurada'}")
        print(f"  - TTS Voice: {cls.OPENAI_TTS_VOICE}")
        print(f"\n🎤 AUDIO:")
        print(f"  - Sample Rate: {cls.AUDIO_SAMPLE_RATE} Hz")
        print(f"  - Canales: {cls.AUDIO_CHANNELS}")
        print(f"  - Duración: {cls.AUDIO_DURATION} segundos")
        print(f"\n🌍 REGIONAL:")
        print(f"  - Timezone: {cls.TIMEZONE}")
        print(f"  - Idioma: {cls.LANGUAGE}")
        print("="*60 + "\n")


def inicializar_sistema() -> bool:
    """
    Inicializa y valida el sistema completo.
    
    Returns:
        bool: True si la inicialización fue exitosa.
    """
    print("\n🚀 Inicializando Sistema de Citas Dental con IA...")
    
    # Crear directorios si no existen
    for directorio in [Config.DATA_DIR, Config.BACKUP_DIR, Config.LOG_DIR]:
        directorio.mkdir(parents=True, exist_ok=True)
        print(f"✅ Directorio verificado: {directorio}")
    
    # Validar configuración
    if not Config.validar_configuracion():
        print("\n❌ Error: La configuración del sistema no es válida.")
        print("Por favor verifica tu archivo .env y los archivos de datos.\n")
        return False
    
    # Mostrar configuración
    if Config.DEBUG_MODE:
        Config.mostrar_configuracion()
    
    print("✅ Sistema inicializado correctamente\n")
    return True


# Exportar configuración
__all__ = ['Config', 'inicializar_sistema']
