"""
Módulo de Gestión de Citas (Appointment Manager)
Maneja la lógica de negocio para crear, consultar, modificar y cancelar citas.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from modules.data_manager import get_data_manager
from modules.utils import (
    validar_fecha, validar_hora, esta_en_horario_atencion,
    es_dia_laboral, obtener_dia_semana, obtener_rango_horarios,
    formatear_fecha_legible, formatear_hora_legible, obtener_timestamp_actual
)
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class AppointmentManager:
    """
    Gestor de citas dentales.
    """
    
    def __init__(self):
        """Inicializa el gestor de citas."""
        self.data_manager = get_data_manager()
        logger.info("AppointmentManager inicializado")
    
    # ==================== CREAR CITA ====================
    
    def crear_cita(self, datos: Dict) -> Tuple[bool, str, Optional[int]]:
        """
        Crea una nueva cita.
        
        Args:
            datos: Diccionario con datos de la cita
            
        Returns:
            Tupla (exito, mensaje, id_cita)
        """
        try:
            # 1. Validar datos
            valido, mensaje_validacion = self._validar_datos_cita(datos)
            if not valido:
                logger.warning(f"Validación fallida: {mensaje_validacion}")
                return False, mensaje_validacion, None
            
            # 2. Verificar disponibilidad
            disponible, mensaje_disponibilidad = self.verificar_disponibilidad(
                datos['fecha'], 
                datos['hora']
            )
            if not disponible:
                logger.warning(f"Horario no disponible: {mensaje_disponibilidad}")
                return False, mensaje_disponibilidad, None
            
            # 3. Obtener o crear paciente
            from modules.patient_manager import get_patient_manager
            patient_manager = get_patient_manager()
            
            paciente_id = patient_manager.obtener_o_crear_paciente(
                nombre=datos['nombre_completo'],
                telefono=datos['telefono']
            )
            
            # 4. Generar ID de cita
            id_cita = self.data_manager.obtener_siguiente_id_cita()
            
            # 5. Obtener duración
            duracion = self.data_manager.obtener_duracion_cita(datos['motivo'])
            
            # 6. Crear objeto cita
            cita = {
                'id': id_cita,
                'paciente_id': paciente_id,
                'nombre_paciente': datos['nombre_completo'],
                'telefono': datos['telefono'],
                'email': datos.get('email'),
                'fecha': datos['fecha'],
                'hora': datos['hora'],
                'duracion_minutos': duracion,
                'motivo': datos['motivo'],
                'descripcion_detallada': datos.get('descripcion', ''),
                'estado': 'confirmada',
                'fecha_creacion': obtener_timestamp_actual(),
                'fecha_modificacion': obtener_timestamp_actual(),
                'recordatorio_enviado': False,
                'notas': '',
                'historial_cambios': [
                    {
                        'fecha': obtener_timestamp_actual(),
                        'accion': 'creacion',
                        'usuario': 'sistema_voz',
                        'detalles': 'Cita creada mediante chat de voz'
                    }
                ]
            }
            
            # 7. Guardar cita
            exito = self.data_manager.agregar_cita(cita)
            
            if exito:
                fecha_leg = formatear_fecha_legible(datos['fecha'])
                hora_leg = formatear_hora_legible(datos['hora'])
                mensaje = f"✅ Cita #{id_cita} creada exitosamente para el {fecha_leg} a las {hora_leg}"
                logger.info(mensaje)
                return True, mensaje, id_cita
            else:
                mensaje = "❌ Error al guardar la cita"
                logger.error(mensaje)
                return False, mensaje, None
                
        except Exception as e:
            mensaje = f"❌ Error al crear cita: {str(e)}"
            logger.error(mensaje)
            return False, mensaje, None
    
    def _validar_datos_cita(self, datos: Dict) -> Tuple[bool, str]:
        """
        Valida los datos de una cita.
        
        Args:
            datos: Datos a validar
            
        Returns:
            Tupla (valido, mensaje)
        """
        # Validar campos requeridos
        campos_requeridos = ['nombre_completo', 'telefono', 'fecha', 'hora', 'motivo']
        
        for campo in campos_requeridos:
            if campo not in datos or not datos[campo]:
                return False, f"Falta el campo requerido: {campo}"
        
        # Validar fecha
        fecha_valida, fecha_obj = validar_fecha(datos['fecha'])
        if not fecha_valida:
            return False, "La fecha proporcionada no es válida o está en el pasado"
        
        # Validar hora
        hora_valida, hora_obj = validar_hora(datos['hora'])
        if not hora_valida:
            return False, "La hora proporcionada no es válida"
        
        # Validar que sea día laboral
        horarios = self.data_manager.obtener_horarios_atencion()
        if not es_dia_laboral(fecha_obj, horarios):
            dia = obtener_dia_semana(datos['fecha'])
            return False, f"No atendemos los {dia}s"
        
        # Validar horario de atención
        dia_semana = obtener_dia_semana(datos['fecha'])
        if not esta_en_horario_atencion(datos['hora'], dia_semana, horarios):
            return False, "La hora está fuera del horario de atención"
        
        return True, "Datos válidos"
    
    # ==================== VERIFICAR DISPONIBILIDAD ====================
    
    def verificar_disponibilidad(self, fecha: str, hora: str) -> Tuple[bool, str]:
        """
        Verifica si un horario está disponible.
        
        Args:
            fecha: Fecha en formato YYYY-MM-DD
            hora: Hora en formato HH:MM
            
        Returns:
            Tupla (disponible, mensaje)
        """
        try:
            # Buscar citas en esa fecha y hora
            citas = self.data_manager.buscar_citas({
                'fecha': fecha,
                'hora': hora
            })
            
            # Filtrar solo citas activas
            citas_activas = [
                c for c in citas
                if c['estado'] in ['confirmada', 'pendiente']
            ]
            
            if citas_activas:
                return False, f"Ya hay una cita agendada para el {formatear_fecha_legible(fecha)} a las {formatear_hora_legible(hora)}"
            
            return True, "Horario disponible"
            
        except Exception as e:
            logger.error(f"Error al verificar disponibilidad: {e}")
            return False, "Error al verificar disponibilidad"
    
    def obtener_horarios_disponibles(self, fecha: str) -> List[str]:
        """
        Obtiene lista de horarios disponibles para una fecha.
        
        Args:
            fecha: Fecha en formato YYYY-MM-DD
            
        Returns:
            Lista de horarios disponibles
        """
        try:
            # Obtener configuración de horarios
            horarios_config = self.data_manager.obtener_horarios_atencion()
            dia_semana = obtener_dia_semana(fecha)
            
            if dia_semana not in horarios_config:
                return []
            
            config_dia = horarios_config[dia_semana]
            
            if not config_dia.get('activo'):
                return []
            
            # Generar todos los horarios posibles
            horarios_posibles = obtener_rango_horarios(
                config_dia['inicio'],
                config_dia['fin'],
                intervalo_minutos=30
            )
            
            # Quitar horarios de almuerzo
            for bloque in config_dia.get('bloques_almuerzo', []):
                horarios_almuerzo = obtener_rango_horarios(
                    bloque['inicio'],
                    bloque['fin'],
                    intervalo_minutos=30
                )
                horarios_posibles = [h for h in horarios_posibles if h not in horarios_almuerzo]
            
            # Filtrar horarios ya ocupados
            citas_dia = self.data_manager.buscar_citas({'fecha': fecha})
            horarios_ocupados = [
                c['hora'] for c in citas_dia
                if c['estado'] in ['confirmada', 'pendiente']
            ]
            
            horarios_disponibles = [
                h for h in horarios_posibles
                if h not in horarios_ocupados
            ]
            
            return horarios_disponibles
            
        except Exception as e:
            logger.error(f"Error al obtener horarios disponibles: {e}")
            return []
    
    # ==================== CONSULTAR CITAS ====================
    
    def buscar_citas_por_paciente(self, nombre: str = None, telefono: str = None) -> List[Dict]:
        """
        Busca citas de un paciente.
        
        Args:
            nombre: Nombre del paciente
            telefono: Teléfono del paciente
            
        Returns:
            Lista de citas
        """
        try:
            if telefono:
                citas = self.data_manager.buscar_citas({'telefono': telefono})
            elif nombre:
                # Buscar por coincidencia parcial de nombre
                todas_citas = self.data_manager.cargar_citas()
                nombre_lower = nombre.lower()
                citas = [
                    c for c in todas_citas
                    if nombre_lower in c['nombre_paciente'].lower()
                ]
            else:
                return []
            
            # Ordenar por fecha descendente
            citas.sort(key=lambda x: (x['fecha'], x['hora']), reverse=True)
            
            return citas
            
        except Exception as e:
            logger.error(f"Error al buscar citas: {e}")
            return []
    
    def obtener_citas_futuras(self) -> List[Dict]:
        """
        Obtiene todas las citas futuras confirmadas.
        
        Returns:
            Lista de citas futuras
        """
        try:
            todas_citas = self.data_manager.cargar_citas()
            hoy = datetime.now().strftime('%Y-%m-%d')
            
            citas_futuras = [
                c for c in todas_citas
                if c['fecha'] >= hoy and c['estado'] == 'confirmada'
            ]
            
            # Ordenar por fecha ascendente
            citas_futuras.sort(key=lambda x: (x['fecha'], x['hora']))
            
            return citas_futuras
            
        except Exception as e:
            logger.error(f"Error al obtener citas futuras: {e}")
            return []
    
    def obtener_cita_por_id(self, id_cita: int) -> Optional[Dict]:
        """
        Obtiene una cita por su ID.
        
        Args:
            id_cita: ID de la cita
            
        Returns:
            Diccionario de la cita o None
        """
        try:
            citas = self.data_manager.buscar_citas({'id': id_cita})
            return citas[0] if citas else None
        except Exception as e:
            logger.error(f"Error al obtener cita: {e}")
            return None
    
    # ==================== MODIFICAR CITA ====================
    
    def modificar_cita(self, id_cita: int, nuevos_datos: Dict) -> Tuple[bool, str]:
        """
        Modifica una cita existente.
        
        Args:
            id_cita: ID de la cita a modificar
            nuevos_datos: Nuevos datos (fecha, hora, motivo, etc.)
            
        Returns:
            Tupla (exito, mensaje)
        """
        try:
            # Verificar que la cita existe
            cita = self.obtener_cita_por_id(id_cita)
            if not cita:
                return False, f"Cita #{id_cita} no encontrada"
            
            # Si se cambia fecha u hora, verificar disponibilidad
            if 'fecha' in nuevos_datos or 'hora' in nuevos_datos:
                nueva_fecha = nuevos_datos.get('fecha', cita['fecha'])
                nueva_hora = nuevos_datos.get('hora', cita['hora'])
                
                # Solo verificar si realmente cambió
                if nueva_fecha != cita['fecha'] or nueva_hora != cita['hora']:
                    disponible, msg = self.verificar_disponibilidad(nueva_fecha, nueva_hora)
                    if not disponible:
                        return False, msg
            
            # Registrar cambio en historial
            cambio = {
                'fecha': obtener_timestamp_actual(),
                'accion': 'modificacion',
                'usuario': 'sistema_voz',
                'detalles': f"Campos modificados: {', '.join(nuevos_datos.keys())}"
            }
            
            if 'historial_cambios' not in cita:
                cita['historial_cambios'] = []
            
            nuevos_datos['historial_cambios'] = cita['historial_cambios'] + [cambio]
            
            # Actualizar cita
            exito = self.data_manager.actualizar_cita(id_cita, nuevos_datos)
            
            if exito:
                mensaje = f"✅ Cita #{id_cita} modificada exitosamente"
                logger.info(mensaje)
                return True, mensaje
            else:
                mensaje = f"❌ Error al modificar cita #{id_cita}"
                logger.error(mensaje)
                return False, mensaje
                
        except Exception as e:
            mensaje = f"❌ Error al modificar cita: {str(e)}"
            logger.error(mensaje)
            return False, mensaje
    
    # ==================== CANCELAR CITA ====================
    
    def cancelar_cita(self, id_cita: int, motivo: str = '') -> Tuple[bool, str]:
        """
        Cancela una cita.
        
        Args:
            id_cita: ID de la cita a cancelar
            motivo: Motivo de cancelación (opcional)
            
        Returns:
            Tupla (exito, mensaje)
        """
        try:
            # Verificar que la cita existe
            cita = self.obtener_cita_por_id(id_cita)
            if not cita:
                return False, f"Cita #{id_cita} no encontrada"
            
            if cita['estado'] == 'cancelada':
                return False, "La cita ya está cancelada"
            
            # Actualizar estado
            exito = self.data_manager.eliminar_cita(id_cita)
            
            if exito:
                mensaje = f"✅ Cita #{id_cita} cancelada exitosamente"
                if motivo:
                    mensaje += f" (Motivo: {motivo})"
                logger.info(mensaje)
                return True, mensaje
            else:
                mensaje = f"❌ Error al cancelar cita #{id_cita}"
                logger.error(mensaje)
                return False, mensaje
                
        except Exception as e:
            mensaje = f"❌ Error al cancelar cita: {str(e)}"
            logger.error(mensaje)
            return False, mensaje


# Singleton instance
_appointment_manager_instance = None


def get_appointment_manager() -> AppointmentManager:
    """
    Obtiene la instancia singleton del AppointmentManager.
    
    Returns:
        Instancia de AppointmentManager
    """
    global _appointment_manager_instance
    
    if _appointment_manager_instance is None:
        _appointment_manager_instance = AppointmentManager()
    
    return _appointment_manager_instance


__all__ = ['AppointmentManager', 'get_appointment_manager']
