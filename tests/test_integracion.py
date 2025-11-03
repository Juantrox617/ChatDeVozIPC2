"""
Pruebas de Integración - Flujo Completo
Tests del flujo completo de agendamiento de citas
"""

import unittest
import os
import json
import tempfile
from datetime import datetime, date, timedelta

from modules.data_manager import DataManager, get_data_manager
from modules.patient_manager import PatientManager
from modules.appointment_manager import AppointmentManager


class TestIntegracionAgendamiento(unittest.TestCase):
    """Tests de integración para el flujo de agendamiento."""
    
    def setUp(self):
        """Configuración antes de cada test."""
        # Crear directorio temporal
        self.temp_dir = tempfile.mkdtemp()
        
        # Configurar data manager con directorio temporal
        self.dm = get_data_manager()
        self.dm.data_dir = self.temp_dir
        
        # Crear archivos de prueba
        self._crear_archivos_base()
        
        # Crear managers
        self.pm = PatientManager()
        self.am = AppointmentManager()
    
    def _crear_archivos_base(self):
        """Crea archivos JSON base."""
        archivos = {
            "citas.json": [],
            "pacientes.json": [],
            "contadores.json": {
                "ultimo_id_cita": 0,
                "ultimo_id_paciente": 0,
                "ultima_actualizacion": datetime.now().isoformat()
            },
            "configuracion.json": {
                "horario_atencion": {
                    "lunes": {"inicio": "08:00", "fin": "18:00"},
                    "martes": {"inicio": "08:00", "fin": "18:00"},
                    "miercoles": {"inicio": "08:00", "fin": "18:00"},
                    "jueves": {"inicio": "08:00", "fin": "18:00"},
                    "viernes": {"inicio": "08:00", "fin": "18:00"},
                    "sabado": {"inicio": "09:00", "fin": "14:00"},
                    "domingo": None
                },
                "duraciones_cita": {
                    "consulta_general": 30,
                    "limpieza": 45,
                    "extraccion": 60
                }
            }
        }
        
        for nombre, contenido in archivos.items():
            path = os.path.join(self.temp_dir, nombre)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(contenido, f, ensure_ascii=False, indent=2)
    
    def tearDown(self):
        """Limpieza después de cada test."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_flujo_completo_nueva_cita_nuevo_paciente(self):
        """
        Prueba el flujo completo de creación de cita con nuevo paciente.
        
        Flujo:
        1. Usuario proporciona datos
        2. Se valida que no existe el paciente
        3. Se crea el paciente
        4. Se verifica disponibilidad
        5. Se crea la cita
        """
        # Datos de la cita
        fecha_futura = (date.today() + timedelta(days=7))
        # Asegurar que es un día hábil (lunes)
        while fecha_futura.weekday() > 4:  # 0=Lunes, 4=Viernes
            fecha_futura += timedelta(days=1)
        
        datos_cita = {
            "paciente_nombre": "Juan Pérez García",
            "paciente_telefono": "1234567890",
            "paciente_email": "juan@example.com",
            "fecha": fecha_futura.isoformat(),
            "hora": "10:00",
            "motivo_consulta": "Consulta General",
            "duracion": 30
        }
        
        # Crear cita
        exito, mensaje, id_cita = self.am.crear_cita(datos_cita)
        
        # Verificaciones
        self.assertTrue(exito, f"Fallo al crear cita: {mensaje}")
        self.assertIsNotNone(id_cita)
        self.assertGreater(id_cita, 0)
        
        # Verificar que se creó el paciente
        paciente = self.pm.buscar_paciente_por_telefono("1234567890")
        self.assertIsNotNone(paciente)
        self.assertEqual(paciente["nombre_completo"], "Juan Pérez García")
        
        # Verificar que se creó la cita
        citas = self.dm.cargar_citas()
        self.assertEqual(len(citas), 1)
        self.assertEqual(citas[0]["id"], id_cita)
        self.assertEqual(citas[0]["estado"], "confirmada")
    
    def test_flujo_completo_nueva_cita_paciente_existente(self):
        """
        Prueba creación de cita para paciente existente.
        
        Flujo:
        1. Se crea un paciente
        2. Usuario solicita cita con mismo teléfono
        3. Se encuentra el paciente existente
        4. Se crea la cita asociada
        """
        # Crear paciente primero
        id_paciente = self.pm.crear_paciente(
            nombre="María García López",
            telefono="9876543210",
            email="maria@example.com"
        )
        
        # Solicitar cita para el mismo paciente
        fecha_futura = (date.today() + timedelta(days=3))
        while fecha_futura.weekday() > 4:
            fecha_futura += timedelta(days=1)
        
        datos_cita = {
            "paciente_nombre": "María García",  # Nombre puede ser diferente
            "paciente_telefono": "9876543210",  # Teléfono es el identificador
            "fecha": fecha_futura.isoformat(),
            "hora": "14:00",
            "motivo_consulta": "Limpieza",
            "duracion": 45
        }
        
        exito, mensaje, id_cita = self.am.crear_cita(datos_cita)
        
        # Verificaciones
        self.assertTrue(exito)
        self.assertIsNotNone(id_cita)
        
        # Verificar que NO se creó un segundo paciente
        pacientes = self.dm.cargar_pacientes()
        self.assertEqual(len(pacientes), 1)
        
        # Verificar que la cita está asociada al paciente correcto
        citas = self.dm.cargar_citas()
        self.assertEqual(citas[0]["paciente_id"], id_paciente)
    
    def test_verificacion_disponibilidad_horario_ocupado(self):
        """
        Prueba que no se permita crear cita en horario ocupado.
        
        Flujo:
        1. Se crea una cita
        2. Se intenta crear otra cita en el mismo horario
        3. Debe rechazarse por conflicto
        """
        fecha_futura = (date.today() + timedelta(days=5))
        while fecha_futura.weekday() > 4:
            fecha_futura += timedelta(days=1)
        
        fecha_str = fecha_futura.isoformat()
        
        # Crear primera cita
        datos_cita_1 = {
            "paciente_nombre": "Paciente Uno",
            "paciente_telefono": "1111111111",
            "fecha": fecha_str,
            "hora": "11:00",
            "motivo_consulta": "Consulta General",
            "duracion": 30
        }
        
        exito1, _, _ = self.am.crear_cita(datos_cita_1)
        self.assertTrue(exito1)
        
        # Intentar crear segunda cita en mismo horario
        datos_cita_2 = {
            "paciente_nombre": "Paciente Dos",
            "paciente_telefono": "2222222222",
            "fecha": fecha_str,
            "hora": "11:00",  # Mismo horario
            "motivo_consulta": "Limpieza",
            "duracion": 45
        }
        
        exito2, mensaje2, _ = self.am.crear_cita(datos_cita_2)
        
        # Debe fallar
        self.assertFalse(exito2)
        self.assertIn("ocupado", mensaje2.lower())
    
    def test_multiples_citas_mismo_paciente(self):
        """
        Prueba que un paciente puede tener múltiples citas.
        
        Flujo:
        1. Crear paciente
        2. Crear varias citas para el mismo paciente
        3. Verificar que todas se asocian correctamente
        """
        # Crear paciente
        id_paciente = self.pm.crear_paciente(
            nombre="Carlos Rodríguez",
            telefono="5555555555"
        )
        
        # Crear múltiples citas
        citas_creadas = []
        base_fecha = date.today() + timedelta(days=1)
        
        for i in range(3):
            fecha = base_fecha + timedelta(days=i * 2)
            while fecha.weekday() > 4:
                fecha += timedelta(days=1)
            
            datos = {
                "paciente_nombre": "Carlos Rodríguez",
                "paciente_telefono": "5555555555",
                "fecha": fecha.isoformat(),
                "hora": f"{9 + i}:00",
                "motivo_consulta": "Consulta General",
                "duracion": 30
            }
            
            exito, _, id_cita = self.am.crear_cita(datos)
            self.assertTrue(exito)
            citas_creadas.append(id_cita)
        
        # Verificar
        self.assertEqual(len(citas_creadas), 3)
        
        # Verificar que todas las citas están asociadas al mismo paciente
        citas = self.dm.buscar_citas({"paciente_id": id_paciente})
        self.assertEqual(len(citas), 3)
    
    def test_cancelacion_cita(self):
        """
        Prueba cancelación de una cita.
        
        Flujo:
        1. Crear cita
        2. Cancelar cita
        3. Verificar cambio de estado
        """
        # Crear cita
        fecha_futura = (date.today() + timedelta(days=10))
        while fecha_futura.weekday() > 4:
            fecha_futura += timedelta(days=1)
        
        datos = {
            "paciente_nombre": "Ana Martínez",
            "paciente_telefono": "3333333333",
            "fecha": fecha_futura.isoformat(),
            "hora": "15:00",
            "motivo_consulta": "Consulta General",
            "duracion": 30
        }
        
        exito, _, id_cita = self.am.crear_cita(datos)
        self.assertTrue(exito)
        
        # Cancelar
        exito_cancel, mensaje_cancel = self.am.cancelar_cita(
            id_cita,
            "Paciente tuvo un imprevisto"
        )
        
        self.assertTrue(exito_cancel)
        
        # Verificar estado
        citas = self.dm.cargar_citas()
        cita = next((c for c in citas if c["id"] == id_cita), None)
        
        self.assertIsNotNone(cita)
        self.assertEqual(cita["estado"], "cancelada")
        self.assertIn("motivo_cancelacion", cita)
    
    def test_obtener_horarios_disponibles(self):
        """
        Prueba obtención de horarios disponibles.
        
        Flujo:
        1. Crear algunas citas
        2. Solicitar horarios disponibles
        3. Verificar que no incluye horarios ocupados
        """
        fecha_futura = (date.today() + timedelta(days=4))
        while fecha_futura.weekday() > 4:
            fecha_futura += timedelta(days=1)
        
        fecha_str = fecha_futura.isoformat()
        
        # Crear cita a las 10:00
        datos = {
            "paciente_nombre": "Test Paciente",
            "paciente_telefono": "4444444444",
            "fecha": fecha_str,
            "hora": "10:00",
            "motivo_consulta": "Consulta General",
            "duracion": 30
        }
        self.am.crear_cita(datos)
        
        # Obtener horarios disponibles
        disponibles = self.am.obtener_horarios_disponibles(fecha_str)
        
        # Verificaciones
        self.assertIsInstance(disponibles, list)
        self.assertNotIn("10:00", disponibles)  # Este está ocupado
        self.assertIn("11:00", disponibles)  # Este debe estar libre


def suite():
    """Crea suite de pruebas."""
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestIntegracionAgendamiento))
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())
