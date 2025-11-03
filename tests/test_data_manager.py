"""
Pruebas Unitarias - Data Manager
Tests para gestión de datos y persistencia JSON
"""

import unittest
import os
import json
import tempfile
from datetime import datetime
from modules.data_manager import DataManager


class TestDataManager(unittest.TestCase):
    """Tests para DataManager."""
    
    def setUp(self):
        """Configuración antes de cada test."""
        # Crear directorio temporal
        self.temp_dir = tempfile.mkdtemp()
        
        # Crear DataManager con directorio temporal
        self.dm = DataManager()
        self.dm.data_dir = self.temp_dir
        
        # Crear archivos de prueba
        self.citas_path = os.path.join(self.temp_dir, "citas.json")
        self.pacientes_path = os.path.join(self.temp_dir, "pacientes.json")
        self.contadores_path = os.path.join(self.temp_dir, "contadores.json")
        
        # Inicializar archivos vacíos
        with open(self.citas_path, 'w', encoding='utf-8') as f:
            json.dump([], f)
        
        with open(self.pacientes_path, 'w', encoding='utf-8') as f:
            json.dump([], f)
        
        with open(self.contadores_path, 'w', encoding='utf-8') as f:
            json.dump({"ultimo_id_cita": 0, "ultimo_id_paciente": 0}, f)
    
    def tearDown(self):
        """Limpieza después de cada test."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_cargar_json_archivo_existente(self):
        """Prueba carga de archivo JSON existente."""
        # Crear datos de prueba
        datos = [{"id": 1, "nombre": "Test"}]
        archivo = os.path.join(self.temp_dir, "test.json")
        
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(datos, f)
        
        # Cargar
        resultado = self.dm.cargar_json(archivo)
        
        self.assertEqual(resultado, datos)
    
    def test_cargar_json_archivo_no_existe(self):
        """Prueba carga de archivo que no existe."""
        archivo = os.path.join(self.temp_dir, "no_existe.json")
        
        resultado = self.dm.cargar_json(archivo, default=[])
        
        self.assertEqual(resultado, [])
    
    def test_guardar_json(self):
        """Prueba guardado de JSON."""
        datos = [{"id": 1, "test": "data"}]
        archivo = os.path.join(self.temp_dir, "guardar.json")
        
        exito = self.dm.guardar_json(archivo, datos)
        
        self.assertTrue(exito)
        self.assertTrue(os.path.exists(archivo))
        
        # Verificar contenido
        with open(archivo, 'r', encoding='utf-8') as f:
            contenido = json.load(f)
        
        self.assertEqual(contenido, datos)
    
    def test_agregar_cita(self):
        """Prueba agregar una cita."""
        cita = {
            "id": 1,
            "paciente_nombre": "Juan Pérez",
            "fecha": "2025-11-03",
            "hora": "10:00"
        }
        
        exito = self.dm.agregar_cita(cita)
        
        self.assertTrue(exito)
        
        # Verificar que se guardó
        citas = self.dm.cargar_json(self.citas_path)
        self.assertEqual(len(citas), 1)
        self.assertEqual(citas[0]["id"], 1)
    
    def test_actualizar_cita(self):
        """Prueba actualizar una cita existente."""
        # Crear cita inicial
        cita = {
            "id": 1,
            "paciente_nombre": "Juan Pérez",
            "fecha": "2025-11-03",
            "hora": "10:00"
        }
        self.dm.agregar_cita(cita)
        
        # Actualizar
        nuevos_datos = {"hora": "11:00"}
        exito = self.dm.actualizar_cita(1, nuevos_datos)
        
        self.assertTrue(exito)
        
        # Verificar cambio
        citas = self.dm.cargar_json(self.citas_path)
        self.assertEqual(citas[0]["hora"], "11:00")
    
    def test_eliminar_cita(self):
        """Prueba eliminar una cita."""
        # Crear citas
        self.dm.agregar_cita({"id": 1, "nombre": "Cita 1"})
        self.dm.agregar_cita({"id": 2, "nombre": "Cita 2"})
        
        # Eliminar
        exito = self.dm.eliminar_cita(1)
        
        self.assertTrue(exito)
        
        # Verificar eliminación
        citas = self.dm.cargar_json(self.citas_path)
        self.assertEqual(len(citas), 1)
        self.assertEqual(citas[0]["id"], 2)
    
    def test_buscar_citas(self):
        """Prueba búsqueda de citas."""
        # Crear citas de prueba
        self.dm.agregar_cita({
            "id": 1,
            "paciente_nombre": "Juan Pérez",
            "fecha": "2025-11-03"
        })
        self.dm.agregar_cita({
            "id": 2,
            "paciente_nombre": "María García",
            "fecha": "2025-11-04"
        })
        
        # Buscar por fecha
        resultado = self.dm.buscar_citas({"fecha": "2025-11-03"})
        
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["paciente_nombre"], "Juan Pérez")
    
    def test_obtener_siguiente_id_cita(self):
        """Prueba obtención de siguiente ID de cita."""
        # Primer ID
        id1 = self.dm.obtener_siguiente_id_cita()
        self.assertEqual(id1, 1)
        
        # Segundo ID
        id2 = self.dm.obtener_siguiente_id_cita()
        self.assertEqual(id2, 2)
        
        # Tercer ID
        id3 = self.dm.obtener_siguiente_id_cita()
        self.assertEqual(id3, 3)
    
    def test_agregar_paciente(self):
        """Prueba agregar un paciente."""
        paciente = {
            "id": 1,
            "nombre_completo": "Juan Pérez",
            "telefono": "1234567890"
        }
        
        exito = self.dm.agregar_paciente(paciente)
        
        self.assertTrue(exito)
        
        # Verificar que se guardó
        pacientes = self.dm.cargar_json(self.pacientes_path)
        self.assertEqual(len(pacientes), 1)
    
    def test_buscar_paciente_por_telefono(self):
        """Prueba búsqueda de paciente por teléfono."""
        # Agregar pacientes
        self.dm.agregar_paciente({
            "id": 1,
            "nombre_completo": "Juan Pérez",
            "telefono": "1234567890"
        })
        self.dm.agregar_paciente({
            "id": 2,
            "nombre_completo": "María García",
            "telefono": "9876543210"
        })
        
        # Buscar
        paciente = self.dm.buscar_paciente_por_telefono("1234567890")
        
        self.assertIsNotNone(paciente)
        self.assertEqual(paciente["nombre_completo"], "Juan Pérez")
    
    def test_buscar_paciente_no_existe(self):
        """Prueba búsqueda de paciente que no existe."""
        paciente = self.dm.buscar_paciente_por_telefono("0000000000")
        
        self.assertIsNone(paciente)


def suite():
    """Crea suite de pruebas."""
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestDataManager))
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())
