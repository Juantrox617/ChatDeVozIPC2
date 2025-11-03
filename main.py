"""
Sistema de Citas Dentales con IA y Voz
Archivo Principal
"""

import sys
import tkinter as tk
from tkinter import messagebox

from modules.config import Config, inicializar_sistema
from modules.logger import obtener_logger
from interface.chat_voz_gui import ChatVozGUI

logger = obtener_logger(__name__)


def verificar_sistema():
    """Verifica que el sistema esté configurado correctamente."""
    try:
        # Verificar si usar Google, Groq o OpenAI (prioridad: Google > Groq > OpenAI)
        if Config.USE_GOOGLE:
            # Verificar Google API Key
            if not Config.GOOGLE_API_KEY:
                messagebox.showerror(
                    "Error de Configuración",
                    "Google Gemini está activado pero no se encontró la API Key.\n\n"
                    "Por favor configura tu API Key en el archivo keys.env:\n"
                    "GOOGLE_API_KEY=tu_api_key_aqui\n\n"
                    "Obtén tu key GRATIS en: https://aistudio.google.com/apikey\n\n"
                    "O desactiva Google: USE_GOOGLE=false"
                )
                return False
            logger.info("✅ Modo GOOGLE GEMINI (GRATIS - Sin voz)")
        elif Config.USE_GROQ:
            # Verificar Groq API Key
            if not Config.GROQ_API_KEY:
                messagebox.showerror(
                    "Error de Configuración",
                    "Groq está activado pero no se encontró la API Key.\n\n"
                    "Por favor configura tu API Key en el archivo keys.env:\n"
                    "GROQ_API_KEY=tu_api_key_aqui\n\n"
                    "O desactiva Groq: USE_GROQ=false"
                )
                return False
            logger.info("✅ Modo GROQ (GRATIS - Sin voz)")
        else:
            # Verificar OpenAI API Key
            if not Config.OPENAI_API_KEY:
                messagebox.showerror(
                    "Error de Configuración",
                    "No se encontró la API Key de OpenAI.\n\n"
                    "Por favor configura tu API Key en el archivo keys.env:\n"
                    "OPENAI_API_KEY=tu_api_key_aqui\n\n"
                    "O activa Google/Groq para modo gratuito:\n"
                    "USE_GOOGLE=true o USE_GROQ=true"
                )
                return False
            logger.info("✅ Modo OpenAI (Con voz)")
        
        # Inicializar sistema (crea directorios y valida)
        if not inicializar_sistema():
            return False
        
        logger.info("✅ Verificación del sistema completada")
        return True
        
    except Exception as e:
        logger.error(f"Error en verificación del sistema: {e}")
        messagebox.showerror(
            "Error",
            f"Error al verificar el sistema:\n{e}\n\n"
            "Revisa el archivo de logs para más detalles."
        )
        return False


def main():
    """Función principal."""
    try:
        logger.info("="*60)
        if Config.USE_GOOGLE:
            logger.info("🦷 Iniciando Sistema de Citas Dentales - MODO GOOGLE GEMINI (GRATIS)")
            logger.warning("⚠️  Sin funciones de voz - Solo chat de texto")
        elif Config.USE_GROQ:
            logger.info("🦷 Iniciando Sistema de Citas Dentales - MODO GROQ (GRATIS)")
            logger.warning("⚠️  Sin funciones de voz - Solo chat de texto")
        else:
            logger.info("🦷 Iniciando Sistema de Citas Dentales con IA y Voz")
        logger.info("="*60)
        
        # Verificar sistema
        if not verificar_sistema():
            logger.error("❌ Fallo en la verificación del sistema")
            return 1
        
        # Crear ventana principal
        root = tk.Tk()
        
        # Configurar tema
        try:
            root.tk.call("source", "azure.tcl")
            root.tk.call("set_theme", "light")
        except:
            pass  # Si no está disponible el tema Azure
        
        # Iniciar aplicación
        app = ChatVozGUI(root)
        
        # Si estamos en modo Google o Groq, deshabilitar botones de voz
        if Config.USE_GOOGLE or Config.USE_GROQ:
            logger.info("🔇 Deshabilitando funciones de voz")
        
        logger.info("✅ Aplicación iniciada correctamente")
        
        # Loop principal
        root.mainloop()
        
        logger.info("👋 Aplicación cerrada")
        return 0
        
    except KeyboardInterrupt:
        logger.info("⚠️ Aplicación interrumpida por el usuario")
        return 0
        
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}", exc_info=True)
        messagebox.showerror(
            "Error Fatal",
            f"Ocurrió un error inesperado:\n{e}\n\n"
            "La aplicación se cerrará."
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
