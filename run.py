"""
Script de Inicialización Rápida
Ejecuta el sistema de citas con voz
"""

import os
import sys

# Agregar directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar y ejecutar main
from main import main

if __name__ == "__main__":
    sys.exit(main())
