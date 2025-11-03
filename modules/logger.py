"""
Sistema de Logging Centralizado
Configura y gestiona todos los logs del sistema.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init(autoreset=True)

class ColoredFormatter(logging.Formatter):
    """
    Formateador de logs con colores para mejor visualización.
    """
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT,
    }
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, '')
        record.levelname = f"{log_color}{record.levelname}{Style.RESET_ALL}"
        return super().format(record)


class LoggerManager:
    """
    Gestor centralizado de logs del sistema.
    """
    
    _loggers = {}
    _initialized = False
    
    @classmethod
    def setup(cls, log_dir: Path, log_level: str = 'INFO'):
        """
        Configura el sistema de logging.
        
        Args:
            log_dir: Directorio donde se guardarán los logs
            log_level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        if cls._initialized:
            return
        
        # Crear directorio de logs si no existe
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Formato de logs
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        date_format = '%Y-%m-%d %H:%M:%S'
        
        # Archivo de log general
        fecha_actual = datetime.now().strftime('%Y-%m-%d')
        log_file = log_dir / f'sistema_{fecha_actual}.log'
        
        # Configurar logging básico
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format,
            datefmt=date_format,
            handlers=[
                # Handler para archivo
                logging.FileHandler(log_file, encoding='utf-8'),
                # Handler para consola con colores
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Aplicar formato con colores al handler de consola
        console_handler = logging.getLogger().handlers[1]
        console_handler.setFormatter(
            ColoredFormatter(log_format, datefmt=date_format)
        )
        
        cls._initialized = True
        logging.info("Sistema de logging inicializado correctamente")
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Obtiene o crea un logger con el nombre especificado.
        
        Args:
            name: Nombre del logger
            
        Returns:
            Logger configurado
        """
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(name)
        return cls._loggers[name]


class ConversationLogger:
    """
    Logger especializado para conversaciones del chat de voz.
    """
    
    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        fecha_actual = datetime.now().strftime('%Y-%m-%d')
        self.log_file = self.log_dir / f'conversaciones_{fecha_actual}.log'
        
        # Logger específico para conversaciones
        self.logger = logging.getLogger('conversaciones')
        self.logger.setLevel(logging.INFO)
        
        # Handler solo para archivo (sin consola)
        if not self.logger.handlers:
            handler = logging.FileHandler(self.log_file, encoding='utf-8')
            handler.setFormatter(
                logging.Formatter('%(asctime)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
            )
            self.logger.addHandler(handler)
    
    def log_usuario(self, mensaje: str):
        """Registra mensaje del usuario."""
        self.logger.info(f"👤 USUARIO: {mensaje}")
    
    def log_asistente(self, mensaje: str):
        """Registra respuesta del asistente."""
        self.logger.info(f"🤖 ASISTENTE: {mensaje}")
    
    def log_accion(self, accion: str):
        """Registra una acción del sistema."""
        self.logger.info(f"⚙️ ACCIÓN: {accion}")
    
    def log_error(self, error: str):
        """Registra un error durante la conversación."""
        self.logger.error(f"❌ ERROR: {error}")
    
    def log_separador(self):
        """Registra un separador visual."""
        self.logger.info("-" * 80)


def obtener_logger(nombre: str) -> logging.Logger:
    """
    Función de conveniencia para obtener un logger.
    
    Args:
        nombre: Nombre del módulo o componente
        
    Returns:
        Logger configurado
    """
    return LoggerManager.get_logger(nombre)


# Exportar funciones principales
__all__ = ['LoggerManager', 'ConversationLogger', 'obtener_logger']
