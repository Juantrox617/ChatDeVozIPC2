"""
Sistema de Citas Dental - Modo TEXTO (Sin OpenAI)
Versión de prueba sin requerir créditos de OpenAI
"""

import sys
import os
from pathlib import Path
from loguru import logger

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from modules.config import inicializar_sistema
from interface.chat_texto_gui import ChatTextoGUI


def verificar_sistema():
    """Verifica que el sistema esté correctamente configurado."""
    try:
        logger.info("🔍 Verificando sistema...")
        
        # Inicializar configuración y crear directorios
        inicializar_sistema()
        
        logger.success("✅ Sistema verificado correctamente")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error en verificación del sistema: {e}")
        return False


def main():
    """Función principal."""
    try:
        # Configurar logger
        logger.remove()
        logger.add(
            sys.stdout,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
            level="INFO"
        )
        
        logger.info("🦷 Iniciando Sistema de Citas Dental - MODO TEXTO")
        logger.warning("⚠️  Modo sin voz - No requiere OpenAI")
        
        # Verificar sistema
        if not verificar_sistema():
            logger.error("No se pudo inicializar el sistema")
            input("\nPresiona Enter para salir...")
            return
        
        # Iniciar interfaz gráfica
        logger.info("🚀 Iniciando interfaz de chat por TEXTO...")
        app = ChatTextoGUI()
        app.mainloop()
        
    except KeyboardInterrupt:
        logger.info("\n👋 Sistema detenido por el usuario")
    except Exception as e:
        logger.error(f"❌ Error inesperado: {e}")
        input("\nPresiona Enter para salir...")


if __name__ == "__main__":
    main()
