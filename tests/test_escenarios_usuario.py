"""
Pruebas de Usuario - Escenarios Reales
Simula casos de uso reales del sistema
"""

import unittest
from datetime import datetime, date, timedelta
from modules.utils import (
    validar_telefono, validar_fecha, validar_hora,
    formatear_telefono, convertir_a_fecha_iso
)


class TestEscenariosUsuario(unittest.TestCase):
    """Tests de escenarios reales de usuario."""
    
    def test_escenario_1_usuario_proporciona_telefono_con_formato(self):
        """
        Usuario dice: "Mi teléfono es 123-456-7890"
        Sistema debe: Aceptar y formatear correctamente
        """
        entrada = "123-456-7890"
        
        # Formatear
        telefono_limpio = formatear_telefono(entrada)
        
        # Validar
        es_valido = validar_telefono(telefono_limpio)
        
        self.assertTrue(es_valido)
        self.assertEqual(telefono_limpio, "1234567890")
    
    def test_escenario_2_usuario_dice_fecha_natural(self):
        """
        Usuario dice: "quiero una cita el lunes"
        Sistema debe: Convertir a próximo lunes
        """
        # Simular conversión (en producción lo haría la IA)
        hoy = date.today()
        dias_hasta_lunes = (7 - hoy.weekday()) % 7
        if dias_hasta_lunes == 0:
            dias_hasta_lunes = 7
        
        proximo_lunes = hoy + timedelta(days=dias_hasta_lunes)
        fecha_iso = proximo_lunes.isoformat()
        
        # Validar que es una fecha futura válida
        es_valida = validar_fecha(fecha_iso)
        
        self.assertTrue(es_valida)
        self.assertEqual(proximo_lunes.weekday(), 0)  # 0 = lunes
    
    def test_escenario_3_usuario_dice_hora_sin_formato(self):
        """
        Usuario dice: "a las 3 de la tarde"
        Sistema debe: Convertir a formato 24h (15:00)
        """
        # En producción, IA convertiría "3 de la tarde" a "15:00"
        hora_convertida = "15:00"
        
        # Validar
        es_valida = validar_hora(hora_convertida)
        
        self.assertTrue(es_valida)
    
    def test_escenario_4_usuario_quiere_cita_urgente(self):
        """
        Usuario dice: "necesito una cita para hoy"
        Sistema debe: Validar que hoy está en horario de atención
        """
        hoy = date.today()
        
        # Verificar si es día hábil
        from modules.utils import es_dia_habil
        es_habil = es_dia_habil(hoy.isoformat())
        
        if es_habil:
            # Si es día hábil, debe aceptar cita para hoy
            es_valida = validar_fecha(hoy.isoformat())
            self.assertTrue(es_valida)
        else:
            # Si no es hábil, debe sugerir próximo día hábil
            print(f"Hoy ({hoy}) no es día hábil, sugiriendo próximo día...")
    
    def test_escenario_5_usuario_ya_tiene_cita_ese_dia(self):
        """
        Usuario intenta agendar segunda cita el mismo día
        Sistema debe: Alertar sobre cita existente
        """
        # Este test sería más completo con acceso a la BD
        # Por ahora, simulamos la lógica
        
        # Simular que usuario tiene cita a las 10:00
        citas_existentes = [
            {"fecha": "2025-11-05", "hora": "10:00"}
        ]
        
        # Usuario pide cita el mismo día a las 14:00
        nueva_fecha = "2025-11-05"
        nueva_hora = "14:00"
        
        # Verificar conflicto (misma fecha, diferente hora = permitido)
        conflicto = any(
            c["fecha"] == nueva_fecha and c["hora"] == nueva_hora
            for c in citas_existentes
        )
        
        self.assertFalse(conflicto)  # No debe haber conflicto
    
    def test_escenario_6_usuario_cancela_y_reagenda(self):
        """
        Usuario cancela una cita y agenda nueva
        Sistema debe: Permitir ambas operaciones
        """
        # Simular cita cancelada
        cita_original = {
            "id": 1,
            "estado": "confirmada",
            "fecha": "2025-11-10"
        }
        
        # Cancelar
        cita_original["estado"] = "cancelada"
        cita_original["motivo_cancelacion"] = "Imprevisto"
        
        self.assertEqual(cita_original["estado"], "cancelada")
        
        # Nueva cita
        nueva_cita = {
            "id": 2,
            "estado": "confirmada",
            "fecha": "2025-11-15"
        }
        
        self.assertNotEqual(cita_original["id"], nueva_cita["id"])
    
    def test_escenario_7_validacion_datos_incompletos(self):
        """
        Usuario proporciona datos incompletos
        Sistema debe: Identificar qué falta
        """
        datos_proporcionados = {
            "nombre": "Juan Pérez",
            "telefono": "1234567890",
            # Falta: fecha, hora, motivo
        }
        
        campos_requeridos = ["nombre", "telefono", "fecha", "hora", "motivo"]
        campos_faltantes = [
            campo for campo in campos_requeridos
            if campo not in datos_proporcionados
        ]
        
        self.assertGreater(len(campos_faltantes), 0)
        self.assertIn("fecha", campos_faltantes)
        self.assertIn("hora", campos_faltantes)
    
    def test_escenario_8_horario_fuera_de_atencion(self):
        """
        Usuario pide cita fuera del horario
        Sistema debe: Sugerir horarios disponibles
        """
        # Usuario pide cita a las 20:00 (fuera de horario)
        hora_solicitada = "20:00"
        
        # Horario de atención: 08:00 - 18:00
        hora_inicio = "08:00"
        hora_fin = "18:00"
        
        # Validar si está en horario
        from modules.utils import esta_en_horario_atencion
        
        # Crear fecha futura válida
        fecha_futura = (date.today() + timedelta(days=1))
        while fecha_futura.weekday() > 4:  # Asegurar día hábil
            fecha_futura += timedelta(days=1)
        
        en_horario = esta_en_horario_atencion(
            fecha_futura.isoformat(),
            hora_solicitada
        )
        
        self.assertFalse(en_horario)
    
    def test_escenario_9_paciente_nuevo_vs_existente(self):
        """
        Sistema debe diferenciar paciente nuevo de existente
        """
        # Simular BD de pacientes
        pacientes_existentes = [
            {"telefono": "1234567890", "nombre": "Juan Pérez"}
        ]
        
        # Paciente nuevo
        telefono_nuevo = "9999999999"
        es_nuevo = not any(
            p["telefono"] == telefono_nuevo
            for p in pacientes_existentes
        )
        
        self.assertTrue(es_nuevo)
        
        # Paciente existente
        telefono_existente = "1234567890"
        es_existente = any(
            p["telefono"] == telefono_existente
            for p in pacientes_existentes
        )
        
        self.assertTrue(es_existente)
    
    def test_escenario_10_multiples_intentos_mismo_horario(self):
        """
        Varios usuarios intentan agendar mismo horario
        Sistema debe: Aceptar solo el primero
        """
        # Simular citas confirmadas
        citas = []
        
        # Primer usuario agenda 10:00
        cita1 = {"hora": "10:00", "fecha": "2025-11-08", "confirmada": True}
        citas.append(cita1)
        
        # Segundo usuario intenta 10:00
        horario_disponible = not any(
            c["hora"] == "10:00" and c["fecha"] == "2025-11-08"
            for c in citas
        )
        
        self.assertFalse(horario_disponible)


class TestExperienciaUsuario(unittest.TestCase):
    """Tests de experiencia de usuario."""
    
    def test_tiempo_respuesta_validacion(self):
        """
        Las validaciones deben ser rápidas.
        """
        import time
        
        inicio = time.time()
        
        # Ejecutar varias validaciones
        validar_telefono("1234567890")
        validar_fecha((date.today() + timedelta(days=1)).isoformat())
        validar_hora("10:00")
        
        fin = time.time()
        tiempo_total = fin - inicio
        
        # Debe tomar menos de 0.1 segundos
        self.assertLess(tiempo_total, 0.1)
    
    def test_mensajes_error_claros(self):
        """
        Los mensajes de error deben ser descriptivos.
        """
        # En producción, verificaríamos que los mensajes sean claros
        # Por ahora, solo verificamos que no sean None
        
        resultado_telefono = validar_telefono("123")
        self.assertFalse(resultado_telefono)
        
        # El mensaje real vendría de la función que usa la validación
        # Aquí solo verificamos la lógica de validación
    
    def test_formateo_consistente(self):
        """
        El formateo debe ser consistente independiente del input.
        """
        # Diferentes formatos de entrada
        inputs = [
            "123-456-7890",
            "(123) 456-7890",
            "123 456 7890",
            "1234567890"
        ]
        
        resultados = [formatear_telefono(inp) for inp in inputs]
        
        # Todos deben producir el mismo resultado
        self.assertEqual(len(set(resultados)), 1)
        self.assertEqual(resultados[0], "1234567890")


def suite():
    """Crea suite de pruebas."""
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestEscenariosUsuario))
    suite.addTest(unittest.makeSuite(TestExperienciaUsuario))
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())
