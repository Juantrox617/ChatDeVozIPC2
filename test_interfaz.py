"""
Script de Prueba Rápida - Interfaz GUI
Verifica que todos los módulos de la interfaz funcionen
"""

import sys
import os

# Agregar path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Prueba las importaciones."""
    print("🔍 Probando importaciones...")
    
    try:
        # Módulos backend
        from modules.config import Config
        print("  ✅ Config")
        
        from modules.logger import obtener_logger
        print("  ✅ Logger")
        
        from modules.data_manager import get_data_manager
        print("  ✅ DataManager")
        
        from modules.utils import validar_telefono, validar_fecha
        print("  ✅ Utils")
        
        from modules.voice_handler import get_voice_handler
        print("  ✅ VoiceHandler")
        
        from modules.ia_assistant import get_ia_assistant
        print("  ✅ IAAssistant")
        
        from modules.appointment_manager import get_appointment_manager
        print("  ✅ AppointmentManager")
        
        from modules.patient_manager import get_patient_manager
        print("  ✅ PatientManager")
        
        # Módulos interfaz
        from interface.chat_voz_gui import ChatVozGUI
        print("  ✅ ChatVozGUI")
        
        from interface.panel_citas import PanelCitasWindow
        print("  ✅ PanelCitasWindow")
        
        print("\n✅ Todas las importaciones exitosas!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error en importaciones: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_config():
    """Prueba la configuración."""
    print("\n🔍 Probando configuración...")
    
    try:
        from modules.config import Config
        config = Config()
        
        print(f"  ✅ API Key configurada: {'Sí' if config.OPENAI_API_KEY else 'No'}")
        print(f"  ✅ Directorio de datos: {config.DATA_DIR}")
        print(f"  ✅ Directorio de logs: {config.LOG_DIR}")
        
        # Verificar archivos de datos
        import os
        for archivo in ['citas.json', 'pacientes.json', 'configuracion.json', 'contadores.json']:
            path = os.path.join(config.DATA_DIR, archivo)
            existe = os.path.exists(path)
            print(f"  {'✅' if existe else '❌'} {archivo}: {'Existe' if existe else 'No existe'}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en configuración: {e}")
        return False


def test_managers():
    """Prueba los managers."""
    print("\n🔍 Probando managers...")
    
    try:
        from modules.data_manager import get_data_manager
        from modules.patient_manager import get_patient_manager
        from modules.appointment_manager import get_appointment_manager
        
        dm = get_data_manager()
        print("  ✅ DataManager inicializado")
        
        pm = get_patient_manager()
        print("  ✅ PatientManager inicializado")
        
        am = get_appointment_manager()
        print("  ✅ AppointmentManager inicializado")
        
        # Contar registros
        citas = dm.cargar_citas()
        pacientes = dm.cargar_pacientes()
        
        print(f"  📊 Citas en sistema: {len(citas)}")
        print(f"  📊 Pacientes en sistema: {len(pacientes)}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en managers: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_gui_creation():
    """Prueba la creación de GUI."""
    print("\n🔍 Probando creación de GUI...")
    
    try:
        import tkinter as tk
        from interface.chat_voz_gui import ChatVozGUI
        
        # Crear ventana
        root = tk.Tk()
        print("  ✅ Ventana Tk creada")
        
        # Crear GUI (no mostrar)
        app = ChatVozGUI(root)
        print("  ✅ ChatVozGUI instanciado")
        
        # Verificar componentes
        assert hasattr(app, 'voice_handler'), "No tiene voice_handler"
        assert hasattr(app, 'ia_assistant'), "No tiene ia_assistant"
        assert hasattr(app, 'appointment_manager'), "No tiene appointment_manager"
        assert hasattr(app, 'patient_manager'), "No tiene patient_manager"
        print("  ✅ Todos los componentes presentes")
        
        # Cerrar sin mostrar
        root.destroy()
        print("  ✅ Ventana destruida correctamente")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en GUI: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Función principal."""
    print("="*60)
    print("🧪 PRUEBA RÁPIDA - Sistema de Citas con Voz")
    print("="*60)
    
    resultados = []
    
    # Ejecutar pruebas
    resultados.append(("Importaciones", test_imports()))
    resultados.append(("Configuración", test_config()))
    resultados.append(("Managers", test_managers()))
    resultados.append(("GUI", test_gui_creation()))
    
    # Resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE PRUEBAS")
    print("="*60)
    
    exitosos = 0
    for nombre, resultado in resultados:
        estado = "✅ PASS" if resultado else "❌ FAIL"
        print(f"{estado} - {nombre}")
        if resultado:
            exitosos += 1
    
    print("="*60)
    print(f"Total: {exitosos}/{len(resultados)} pruebas exitosas")
    
    if exitosos == len(resultados):
        print("\n🎉 ¡TODAS LAS PRUEBAS PASARON!")
        print("✅ El sistema está listo para usarse")
        print("\n🚀 Para iniciar la aplicación ejecuta:")
        print("   python run.py")
        return 0
    else:
        print("\n⚠️ Algunas pruebas fallaron")
        print("Revisa los errores arriba para más detalles")
        return 1


if __name__ == "__main__":
    sys.exit(main())
