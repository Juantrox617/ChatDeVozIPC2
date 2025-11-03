"""
Script de Ejecución de Todas las Pruebas
Ejecuta todas las pruebas unitarias e de integración
"""

import unittest
import sys
import os
from io import StringIO

# Agregar directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def cargar_todas_las_pruebas():
    """Carga todas las pruebas del proyecto."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Directorio de tests
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Descubrir y agregar todas las pruebas
    discovered_tests = loader.discover(tests_dir, pattern='test_*.py')
    suite.addTests(discovered_tests)
    
    return suite


def ejecutar_pruebas_con_reporte():
    """Ejecuta las pruebas y genera un reporte detallado."""
    print("="*70)
    print("🧪 EJECUTANDO SUITE COMPLETA DE PRUEBAS")
    print("="*70)
    print()
    
    # Cargar pruebas
    suite = cargar_todas_las_pruebas()
    
    # Ejecutar con verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    resultado = runner.run(suite)
    
    # Reporte final
    print()
    print("="*70)
    print("📊 RESUMEN DE PRUEBAS")
    print("="*70)
    print(f"Total de pruebas ejecutadas: {resultado.testsRun}")
    print(f"✅ Exitosas: {resultado.testsRun - len(resultado.failures) - len(resultado.errors)}")
    print(f"❌ Fallidas: {len(resultado.failures)}")
    print(f"⚠️  Errores: {len(resultado.errors)}")
    print(f"⏭️  Omitidas: {len(resultado.skipped)}")
    print("="*70)
    
    # Detalles de fallos
    if resultado.failures:
        print()
        print("❌ PRUEBAS FALLIDAS:")
        print("-"*70)
        for test, traceback in resultado.failures:
            print(f"\n{test}:")
            print(traceback)
    
    # Detalles de errores
    if resultado.errors:
        print()
        print("⚠️  ERRORES EN PRUEBAS:")
        print("-"*70)
        for test, traceback in resultado.errors:
            print(f"\n{test}:")
            print(traceback)
    
    # Mensaje final
    print()
    if resultado.wasSuccessful():
        print("🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
        return 0
    else:
        print("💥 ALGUNAS PRUEBAS FALLARON")
        return 1


def ejecutar_pruebas_especificas(nombre_archivo):
    """Ejecuta solo las pruebas de un archivo específico."""
    print(f"🧪 Ejecutando pruebas de: {nombre_archivo}")
    print("="*70)
    
    # Importar el módulo
    module_name = f"tests.{nombre_archivo.replace('.py', '')}"
    
    try:
        module = __import__(module_name, fromlist=[''])
        
        # Obtener suite del módulo
        if hasattr(module, 'suite'):
            suite = module.suite()
        else:
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromModule(module)
        
        # Ejecutar
        runner = unittest.TextTestRunner(verbosity=2)
        resultado = runner.run(suite)
        
        return 0 if resultado.wasSuccessful() else 1
        
    except Exception as e:
        print(f"❌ Error al cargar pruebas: {e}")
        import traceback
        traceback.print_exc()
        return 1


def main():
    """Función principal."""
    if len(sys.argv) > 1:
        # Ejecutar prueba específica
        nombre_archivo = sys.argv[1]
        if not nombre_archivo.endswith('.py'):
            nombre_archivo += '.py'
        return ejecutar_pruebas_especificas(nombre_archivo)
    else:
        # Ejecutar todas las pruebas
        return ejecutar_pruebas_con_reporte()


if __name__ == "__main__":
    sys.exit(main())
