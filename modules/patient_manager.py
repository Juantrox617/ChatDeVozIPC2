"""
Módulo de Gestión de Pacientes (Patient Manager)
Maneja la lógica de negocio para pacientes.
"""

from typing import Optional, Dict, List
from modules.data_manager import get_data_manager
from modules.utils import (
    validar_telefono, validar_email, formatear_telefono,
    capitalizar_nombre, obtener_timestamp_actual
)
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class PatientManager:
    """
    Gestor de pacientes de la clínica.
    """
    
    def __init__(self):
        """Inicializa el gestor de pacientes."""
        self.data_manager = get_data_manager()
        logger.info("PatientManager inicializado")
    
    # ==================== CREAR/OBTENER PACIENTE ====================
    
    def obtener_o_crear_paciente(self, nombre: str, telefono: str, email: str = None) -> int:
        """
        Busca un paciente por teléfono, si no existe lo crea.
        
        Args:
            nombre: Nombre del paciente
            telefono: Teléfono del paciente
            email: Email del paciente (opcional)
            
        Returns:
            ID del paciente
        """
        try:
            # Formatear teléfono
            telefono_limpio = formatear_telefono(telefono)
            
            # Buscar paciente existente
            paciente = self.data_manager.buscar_paciente_por_telefono(telefono_limpio)
            
            if paciente:
                logger.info(f"Paciente encontrado: {paciente['nombre_completo']} (ID: {paciente['id']})")
                return paciente['id']
            
            # Crear nuevo paciente
            logger.info(f"Creando nuevo paciente: {nombre}")
            return self.crear_paciente(nombre, telefono_limpio, email)
            
        except Exception as e:
            logger.error(f"Error al obtener/crear paciente: {e}")
            raise
    
    def crear_paciente(
        self, 
        nombre: str, 
        telefono: str, 
        email: str = None,
        **kwargs
    ) -> int:
        """
        Crea un nuevo paciente.
        
        Args:
            nombre: Nombre completo
            telefono: Teléfono (10 dígitos)
            email: Email (opcional)
            **kwargs: Otros datos opcionales
            
        Returns:
            ID del nuevo paciente
        """
        try:
            # Validar teléfono
            if not validar_telefono(telefono):
                raise ValueError("Teléfono inválido")
            
            # Validar email si se proporciona
            if email and not validar_email(email):
                raise ValueError("Email inválido")
            
            # Formatear datos
            telefono_limpio = formatear_telefono(telefono)
            nombre_capitalizado = capitalizar_nombre(nombre)
            
            # Generar ID
            id_paciente = self.data_manager.obtener_siguiente_id_paciente()
            
            # Crear objeto paciente
            paciente = {
                'id': id_paciente,
                'nombre_completo': nombre_capitalizado,
                'fecha_nacimiento': kwargs.get('fecha_nacimiento'),
                'edad': kwargs.get('edad'),
                'telefono': telefono_limpio,
                'email': email,
                'direccion': kwargs.get('direccion'),
                'ciudad': kwargs.get('ciudad'),
                'codigo_postal': kwargs.get('codigo_postal'),
                'sexo': kwargs.get('sexo'),
                'tipo_sangre': kwargs.get('tipo_sangre'),
                'alergias': kwargs.get('alergias', []),
                'enfermedades_cronicas': kwargs.get('enfermedades_cronicas', []),
                'medicamentos_actuales': kwargs.get('medicamentos_actuales', []),
                'contacto_emergencia': kwargs.get('contacto_emergencia', {}),
                'fecha_registro': obtener_timestamp_actual(),
                'ultima_visita': None,
                'total_citas': 0,
                'citas_canceladas': 0,
                'notas_medicas': kwargs.get('notas_medicas', ''),
                'activo': True
            }
            
            # Guardar paciente
            exito = self.data_manager.agregar_paciente(paciente)
            
            if exito:
                logger.info(f"✅ Paciente creado: {nombre_capitalizado} (ID: {id_paciente})")
                return id_paciente
            else:
                raise Exception("Error al guardar paciente")
                
        except Exception as e:
            logger.error(f"Error al crear paciente: {e}")
            raise
    
    # ==================== BUSCAR PACIENTES ====================
    
    def buscar_paciente_por_telefono(self, telefono: str) -> Optional[Dict]:
        """
        Busca un paciente por su teléfono.
        
        Args:
            telefono: Número de teléfono
            
        Returns:
            Diccionario del paciente o None
        """
        try:
            telefono_limpio = formatear_telefono(telefono)
            paciente = self.data_manager.buscar_paciente_por_telefono(telefono_limpio)
            
            if paciente:
                logger.debug(f"Paciente encontrado por teléfono: {paciente['nombre_completo']}")
            else:
                logger.debug(f"No se encontró paciente con teléfono: {telefono}")
            
            return paciente
            
        except Exception as e:
            logger.error(f"Error al buscar paciente por teléfono: {e}")
            return None
    
    def buscar_pacientes_por_nombre(self, nombre: str) -> List[Dict]:
        """
        Busca pacientes por nombre (coincidencia parcial).
        
        Args:
            nombre: Nombre o parte del nombre
            
        Returns:
            Lista de pacientes que coinciden
        """
        try:
            pacientes = self.data_manager.buscar_pacientes_por_nombre(nombre)
            
            logger.debug(f"Encontrados {len(pacientes)} pacientes con nombre '{nombre}'")
            
            return pacientes
            
        except Exception as e:
            logger.error(f"Error al buscar pacientes por nombre: {e}")
            return []
    
    def obtener_paciente_por_id(self, id_paciente: int) -> Optional[Dict]:
        """
        Obtiene un paciente por su ID.
        
        Args:
            id_paciente: ID del paciente
            
        Returns:
            Diccionario del paciente o None
        """
        try:
            pacientes = self.data_manager.cargar_pacientes()
            
            for paciente in pacientes:
                if paciente['id'] == id_paciente:
                    return paciente
            
            return None
            
        except Exception as e:
            logger.error(f"Error al obtener paciente: {e}")
            return None
    
    # ==================== ACTUALIZAR PACIENTE ====================
    
    def actualizar_paciente(self, id_paciente: int, nuevos_datos: Dict) -> bool:
        """
        Actualiza información de un paciente.
        
        Args:
            id_paciente: ID del paciente
            nuevos_datos: Datos a actualizar
            
        Returns:
            True si se actualizó exitosamente
        """
        try:
            pacientes = self.data_manager.cargar_pacientes()
            
            for paciente in pacientes:
                if paciente['id'] == id_paciente:
                    # Actualizar campos
                    paciente.update(nuevos_datos)
                    
                    # Guardar cambios
                    exito = self.data_manager.guardar_pacientes(pacientes)
                    
                    if exito:
                        logger.info(f"✅ Paciente {id_paciente} actualizado")
                    
                    return exito
            
            logger.warning(f"Paciente {id_paciente} no encontrado")
            return False
            
        except Exception as e:
            logger.error(f"Error al actualizar paciente: {e}")
            return False
    
    # ==================== ESTADÍSTICAS ====================
    
    def obtener_historial_citas_paciente(self, id_paciente: int) -> List[Dict]:
        """
        Obtiene el historial de citas de un paciente.
        
        Args:
            id_paciente: ID del paciente
            
        Returns:
            Lista de citas del paciente
        """
        try:
            citas = self.data_manager.buscar_citas({'paciente_id': id_paciente})
            
            # Ordenar por fecha descendente
            citas.sort(key=lambda x: (x['fecha'], x['hora']), reverse=True)
            
            return citas
            
        except Exception as e:
            logger.error(f"Error al obtener historial: {e}")
            return []
    
    def actualizar_estadisticas_paciente(self, id_paciente: int):
        """
        Actualiza las estadísticas de un paciente.
        
        Args:
            id_paciente: ID del paciente
        """
        try:
            # Obtener todas las citas del paciente
            citas = self.obtener_historial_citas_paciente(id_paciente)
            
            if not citas:
                return
            
            # Calcular estadísticas
            total_citas = len(citas)
            citas_canceladas = len([c for c in citas if c['estado'] == 'cancelada'])
            
            # Última visita (citas completadas)
            citas_completadas = [c for c in citas if c['estado'] == 'completada']
            ultima_visita = citas_completadas[0]['fecha'] if citas_completadas else None
            
            # Actualizar paciente
            self.actualizar_paciente(id_paciente, {
                'total_citas': total_citas,
                'citas_canceladas': citas_canceladas,
                'ultima_visita': ultima_visita
            })
            
            logger.debug(f"Estadísticas actualizadas para paciente {id_paciente}")
            
        except Exception as e:
            logger.error(f"Error al actualizar estadísticas: {e}")
    
    # ==================== LISTAR PACIENTES ====================
    
    def listar_todos_pacientes(self) -> List[Dict]:
        """
        Lista todos los pacientes activos.
        
        Returns:
            Lista de pacientes
        """
        try:
            pacientes = self.data_manager.cargar_pacientes()
            
            # Filtrar solo activos
            pacientes_activos = [p for p in pacientes if p.get('activo', True)]
            
            # Ordenar por nombre
            pacientes_activos.sort(key=lambda x: x['nombre_completo'])
            
            return pacientes_activos
            
        except Exception as e:
            logger.error(f"Error al listar pacientes: {e}")
            return []
    
    def contar_pacientes(self) -> int:
        """
        Cuenta el número total de pacientes.
        
        Returns:
            Número de pacientes
        """
        try:
            pacientes = self.listar_todos_pacientes()
            return len(pacientes)
        except Exception as e:
            logger.error(f"Error al contar pacientes: {e}")
            return 0


# Singleton instance
_patient_manager_instance = None


def get_patient_manager() -> PatientManager:
    """
    Obtiene la instancia singleton del PatientManager.
    
    Returns:
        Instancia de PatientManager
    """
    global _patient_manager_instance
    
    if _patient_manager_instance is None:
        _patient_manager_instance = PatientManager()
    
    return _patient_manager_instance


__all__ = ['PatientManager', 'get_patient_manager']
