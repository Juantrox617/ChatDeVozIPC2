"""
Pruebas Unitarias - Módulo de Utilidades
Tests para validaciones, formateo y conversiones
"""

import unittest
from datetime import datetime, date, timedelta
from modules.utils import (
    # Validaciones
    validar_telefono, validar_email, validar_fecha, validar_hora,
    validar_nombre, validar_motivo_consulta, esta_en_horario_atencion,
    # Formateo
    formatear_telefono, formatear_fecha_legible, formatear_hora,
    capitalizar_nombre,
    # Generación
    generar_id_unico, obtener_timestamp_actual,
    # Cálculos
    calcular_diferencia_dias, obtener_fecha_futura,
    obtener_rango_horarios, es_dia_habil,
    # Parsing
    extraer_numero, limpiar_texto, convertir_a_fecha_iso
)


class TestValidaciones(unittest.TestCase):
    """Tests para funciones de validación."""
    
    def test_validar_telefono_valido(self):
        """Prueba teléfonos válidos."""
        self.assertTrue(validar_telefono("1234567890"))
        self.assertTrue(validar_telefono("9876543210"))
        self.assertTrue(validar_telefono("5555555555"))
    
    def test_validar_telefono_invalido(self):
        """Prueba teléfonos inválidos."""
        self.assertFalse(validar_telefono("123"))  # Muy corto
        self.assertFalse(validar_telefono("12345678901"))  # Muy largo
        self.assertFalse(validar_telefono("abcdefghij"))  # Letras
        self.assertFalse(validar_telefono(""))  # Vacío
        self.assertFalse(validar_telefono(None))  # None
    
    def test_validar_email_valido(self):
        """Prueba emails válidos."""
        self.assertTrue(validar_email("test@example.com"))
        self.assertTrue(validar_email("user.name@domain.co"))
        self.assertTrue(validar_email("info@clinic-dental.com"))
    
    def test_validar_email_invalido(self):
        """Prueba emails inválidos."""
        self.assertFalse(validar_email("invalid"))
        self.assertFalse(validar_email("@example.com"))
        self.assertFalse(validar_email("user@"))
        self.assertFalse(validar_email(""))
    
    def test_validar_fecha_valida(self):
        """Prueba fechas válidas."""
        futuro = (date.today() + timedelta(days=1)).isoformat()
        self.assertTrue(validar_fecha(futuro))
        
        hoy = date.today().isoformat()
        self.assertTrue(validar_fecha(hoy))
    
    def test_validar_fecha_invalida(self):
        """Prueba fechas inválidas."""
        # Fecha pasada
        pasado = (date.today() - timedelta(days=1)).isoformat()
        self.assertFalse(validar_fecha(pasado))
        
        # Formato inválido
        self.assertFalse(validar_fecha("2025/11/02"))
        self.assertFalse(validar_fecha("invalid"))
    
    def test_validar_hora_valida(self):
        """Prueba horas válidas."""
        self.assertTrue(validar_hora("09:00"))
        self.assertTrue(validar_hora("14:30"))
        self.assertTrue(validar_hora("17:45"))
    
    def test_validar_hora_invalida(self):
        """Prueba horas inválidas."""
        self.assertFalse(validar_hora("25:00"))  # Hora inválida
        self.assertFalse(validar_hora("10:60"))  # Minuto inválido
        self.assertFalse(validar_hora("9:00"))   # Formato incorrecto
        self.assertFalse(validar_hora("invalid"))
    
    def test_validar_nombre(self):
        """Prueba validación de nombres."""
        self.assertTrue(validar_nombre("Juan Pérez"))
        self.assertTrue(validar_nombre("María García López"))
        self.assertFalse(validar_nombre("A"))  # Muy corto
        self.assertFalse(validar_nombre(""))
    
    def test_esta_en_horario_atencion(self):
        """Prueba verificación de horario."""
        # Lunes 9:00 - debe estar en horario
        self.assertTrue(esta_en_horario_atencion("2025-11-03", "09:00"))
        
        # Domingo - no debe estar en horario
        self.assertFalse(esta_en_horario_atencion("2025-11-02", "10:00"))


class TestFormateo(unittest.TestCase):
    """Tests para funciones de formateo."""
    
    def test_formatear_telefono(self):
        """Prueba formateo de teléfono."""
        self.assertEqual(formatear_telefono("123-456-7890"), "1234567890")
        self.assertEqual(formatear_telefono("(123) 456-7890"), "1234567890")
        self.assertEqual(formatear_telefono("123 456 7890"), "1234567890")
    
    def test_formatear_fecha_legible(self):
        """Prueba formateo de fecha."""
        resultado = formatear_fecha_legible("2025-11-02")
        self.assertIn("2025", resultado)
        self.assertIsInstance(resultado, str)
    
    def test_formatear_hora(self):
        """Prueba formateo de hora."""
        self.assertEqual(formatear_hora("09:00"), "09:00 AM")
        self.assertEqual(formatear_hora("13:00"), "01:00 PM")
        self.assertEqual(formatear_hora("00:00"), "12:00 AM")
    
    def test_capitalizar_nombre(self):
        """Prueba capitalización de nombres."""
        self.assertEqual(capitalizar_nombre("juan pérez"), "Juan Pérez")
        self.assertEqual(capitalizar_nombre("MARÍA GARCÍA"), "María García")


class TestGeneracion(unittest.TestCase):
    """Tests para funciones de generación."""
    
    def test_generar_id_unico(self):
        """Prueba generación de ID único."""
        id1 = generar_id_unico()
        id2 = generar_id_unico()
        
        self.assertIsInstance(id1, str)
        self.assertNotEqual(id1, id2)
        self.assertGreater(len(id1), 10)
    
    def test_obtener_timestamp_actual(self):
        """Prueba obtención de timestamp."""
        timestamp = obtener_timestamp_actual()
        
        self.assertIsInstance(timestamp, str)
        self.assertIn("T", timestamp)  # Formato ISO


class TestCalculos(unittest.TestCase):
    """Tests para funciones de cálculo."""
    
    def test_calcular_diferencia_dias(self):
        """Prueba cálculo de diferencia de días."""
        hoy = date.today().isoformat()
        manana = (date.today() + timedelta(days=1)).isoformat()
        
        diferencia = calcular_diferencia_dias(hoy, manana)
        self.assertEqual(diferencia, 1)
    
    def test_obtener_fecha_futura(self):
        """Prueba obtención de fecha futura."""
        hoy = date.today()
        futura = obtener_fecha_futura(7)
        
        self.assertEqual(futura, (hoy + timedelta(days=7)).isoformat())
    
    def test_obtener_rango_horarios(self):
        """Prueba generación de rango de horarios."""
        horarios = obtener_rango_horarios("09:00", "11:00", 30)
        
        self.assertIsInstance(horarios, list)
        self.assertIn("09:00", horarios)
        self.assertIn("09:30", horarios)
        self.assertIn("10:00", horarios)
        self.assertIn("10:30", horarios)
    
    def test_es_dia_habil(self):
        """Prueba verificación de día hábil."""
        # Lunes 3 de noviembre 2025
        self.assertTrue(es_dia_habil("2025-11-03"))
        
        # Domingo 2 de noviembre 2025
        self.assertFalse(es_dia_habil("2025-11-02"))


class TestParsing(unittest.TestCase):
    """Tests para funciones de parsing."""
    
    def test_extraer_numero(self):
        """Prueba extracción de números."""
        self.assertEqual(extraer_numero("Mi teléfono es 1234567890"), "1234567890")
        self.assertEqual(extraer_numero("Cita #42"), "42")
        self.assertEqual(extraer_numero("No hay números aquí"), "")
    
    def test_limpiar_texto(self):
        """Prueba limpieza de texto."""
        self.assertEqual(limpiar_texto("  Hola  Mundo  "), "hola mundo")
        self.assertEqual(limpiar_texto("Texto\nCon\nSaltos"), "texto con saltos")
    
    def test_convertir_a_fecha_iso(self):
        """Prueba conversión a fecha ISO."""
        # Fecha válida
        resultado = convertir_a_fecha_iso("2025-11-02")
        self.assertEqual(resultado, "2025-11-02")
        
        # Fecha inválida
        resultado = convertir_a_fecha_iso("invalid")
        self.assertIsNone(resultado)


def suite():
    """Crea suite de pruebas."""
    suite = unittest.TestSuite()
    
    # Agregar tests
    suite.addTest(unittest.makeSuite(TestValidaciones))
    suite.addTest(unittest.makeSuite(TestFormateo))
    suite.addTest(unittest.makeSuite(TestGeneracion))
    suite.addTest(unittest.makeSuite(TestCalculos))
    suite.addTest(unittest.makeSuite(TestParsing))
    
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())
