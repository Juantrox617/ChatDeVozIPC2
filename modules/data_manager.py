"""
Módulo de Gestión de Datos (Data Manager)
Maneja todas las operaciones de lectura/escritura de archivos JSON.
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class DataManager:
    """
    Clase para gestionar la persistencia de datos en archivos JSON.
    """
    
    def __init__(self, data_dir: Path):
        """
        Inicializa el gestor de datos.
        
        Args:
            data_dir: Directorio donde se encuentran los archivos JSON
        """
        self.data_dir = data_dir
        self.citas_file = data_dir / 'citas.json'
        self.pacientes_file = data_dir / 'pacientes.json'
        self.config_file = data_dir / 'configuracion.json'
        self.contadores_file = data_dir / 'contadores.json'
        
        logger.info(f"DataManager inicializado en: {data_dir}")
    
    # ==================== OPERACIONES GENÉRICAS ====================
    
    def cargar_json(self, archivo: Path) -> Any:
        """
        Carga datos desde un archivo JSON.
        
        Args:
            archivo: Ruta al archivo JSON
            
        Returns:
            Datos cargados desde el archivo
        """
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            logger.debug(f"Archivo cargado: {archivo.name}")
            return datos
        except FileNotFoundError:
            logger.error(f"Archivo no encontrado: {archivo}")
            return [] if 'citas' in str(archivo) or 'pacientes' in str(archivo) else {}
        except json.JSONDecodeError as e:
            logger.error(f"Error al decodificar JSON en {archivo}: {e}")
            return [] if 'citas' in str(archivo) or 'pacientes' in str(archivo) else {}
    
    def guardar_json(self, archivo: Path, datos: Any, crear_backup: bool = True) -> bool:
        """
        Guarda datos en un archivo JSON.
        
        Args:
            archivo: Ruta al archivo JSON
            datos: Datos a guardar
            crear_backup: Si se debe crear un backup antes de guardar
            
        Returns:
            True si se guardó exitosamente
        """
        try:
            # Crear backup si el archivo existe
            if crear_backup and archivo.exists():
                self._crear_backup(archivo)
            
            # Guardar datos
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"Archivo guardado: {archivo.name}")
            return True
            
        except Exception as e:
            logger.error(f"Error al guardar {archivo}: {e}")
            return False
    
    def _crear_backup(self, archivo: Path):
        """Crea un backup del archivo."""
        try:
            backup_dir = self.data_dir.parent / 'backups'
            backup_dir.mkdir(exist_ok=True)
            
            fecha = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            nombre_backup = f"{archivo.stem}_{fecha}{archivo.suffix}"
            ruta_backup = backup_dir / nombre_backup
            
            shutil.copy2(archivo, ruta_backup)
            logger.debug(f"Backup creado: {nombre_backup}")
            
        except Exception as e:
            logger.warning(f"No se pudo crear backup: {e}")
    
    # ==================== GESTIÓN DE CITAS ====================
    
    def cargar_citas(self) -> List[Dict]:
        """Carga todas las citas."""
        return self.cargar_json(self.citas_file)
    
    def guardar_citas(self, citas: List[Dict]) -> bool:
        """Guarda todas las citas."""
        return self.guardar_json(self.citas_file, citas)
    
    def agregar_cita(self, cita: Dict) -> bool:
        """
        Agrega una nueva cita.
        
        Args:
            cita: Diccionario con los datos de la cita
            
        Returns:
            True si se agregó exitosamente
        """
        try:
            citas = self.cargar_citas()
            citas.append(cita)
            resultado = self.guardar_citas(citas)
            
            if resultado:
                logger.info(f"Cita agregada: ID {cita.get('id')}")
            
            return resultado
            
        except Exception as e:
            logger.error(f"Error al agregar cita: {e}")
            return False
    
    def actualizar_cita(self, id_cita: int, datos_nuevos: Dict) -> bool:
        """
        Actualiza una cita existente.
        
        Args:
            id_cita: ID de la cita a actualizar
            datos_nuevos: Datos a actualizar
            
        Returns:
            True si se actualizó exitosamente
        """
        try:
            citas = self.cargar_citas()
            
            for cita in citas:
                if cita['id'] == id_cita:
                    # Actualizar campos
                    cita.update(datos_nuevos)
                    cita['fecha_modificacion'] = datetime.now().isoformat()
                    
                    # Guardar cambios
                    resultado = self.guardar_citas(citas)
                    
                    if resultado:
                        logger.info(f"Cita actualizada: ID {id_cita}")
                    
                    return resultado
            
            logger.warning(f"Cita no encontrada: ID {id_cita}")
            return False
            
        except Exception as e:
            logger.error(f"Error al actualizar cita: {e}")
            return False
    
    def eliminar_cita(self, id_cita: int) -> bool:
        """
        Elimina (cancela) una cita.
        
        Args:
            id_cita: ID de la cita a eliminar
            
        Returns:
            True si se eliminó exitosamente
        """
        return self.actualizar_cita(id_cita, {
            'estado': 'cancelada',
            'fecha_modificacion': datetime.now().isoformat()
        })
    
    def buscar_citas(self, filtro: Dict) -> List[Dict]:
        """
        Busca citas según criterios.
        
        Args:
            filtro: Diccionario con criterios de búsqueda
            
        Returns:
            Lista de citas que cumplen los criterios
        """
        citas = self.cargar_citas()
        resultado = []
        
        for cita in citas:
            cumple = True
            for campo, valor in filtro.items():
                if campo not in cita or cita[campo] != valor:
                    cumple = False
                    break
            
            if cumple:
                resultado.append(cita)
        
        return resultado
    
    # ==================== GESTIÓN DE PACIENTES ====================
    
    def cargar_pacientes(self) -> List[Dict]:
        """Carga todos los pacientes."""
        return self.cargar_json(self.pacientes_file)
    
    def guardar_pacientes(self, pacientes: List[Dict]) -> bool:
        """Guarda todos los pacientes."""
        return self.guardar_json(self.pacientes_file, pacientes)
    
    def agregar_paciente(self, paciente: Dict) -> bool:
        """
        Agrega un nuevo paciente.
        
        Args:
            paciente: Diccionario con los datos del paciente
            
        Returns:
            True si se agregó exitosamente
        """
        try:
            pacientes = self.cargar_pacientes()
            pacientes.append(paciente)
            resultado = self.guardar_pacientes(pacientes)
            
            if resultado:
                logger.info(f"Paciente agregado: ID {paciente.get('id')}")
            
            return resultado
            
        except Exception as e:
            logger.error(f"Error al agregar paciente: {e}")
            return False
    
    def buscar_paciente_por_telefono(self, telefono: str) -> Optional[Dict]:
        """
        Busca un paciente por su número de teléfono.
        
        Args:
            telefono: Número de teléfono
            
        Returns:
            Diccionario del paciente o None si no se encuentra
        """
        pacientes = self.cargar_pacientes()
        
        for paciente in pacientes:
            if paciente.get('telefono') == telefono:
                return paciente
        
        return None
    
    def buscar_pacientes_por_nombre(self, nombre: str) -> List[Dict]:
        """
        Busca pacientes por nombre (coincidencia parcial).
        
        Args:
            nombre: Nombre o parte del nombre
            
        Returns:
            Lista de pacientes que coinciden
        """
        pacientes = self.cargar_pacientes()
        nombre_lower = nombre.lower()
        
        resultado = [
            p for p in pacientes
            if nombre_lower in p.get('nombre_completo', '').lower()
        ]
        
        return resultado
    
    # ==================== GESTIÓN DE CONTADORES ====================
    
    def cargar_contadores(self) -> Dict:
        """Carga los contadores de IDs."""
        return self.cargar_json(self.contadores_file)
    
    def guardar_contadores(self, contadores: Dict) -> bool:
        """Guarda los contadores de IDs."""
        return self.guardar_json(self.contadores_file, contadores, crear_backup=False)
    
    def obtener_siguiente_id_cita(self) -> int:
        """
        Obtiene y actualiza el siguiente ID de cita.
        
        Returns:
            Nuevo ID de cita
        """
        contadores = self.cargar_contadores()
        nuevo_id = contadores.get('ultimo_id_cita', 0) + 1
        contadores['ultimo_id_cita'] = nuevo_id
        contadores['total_citas_historico'] = contadores.get('total_citas_historico', 0) + 1
        contadores['ultima_actualizacion'] = datetime.now().isoformat()
        self.guardar_contadores(contadores)
        return nuevo_id
    
    def obtener_siguiente_id_paciente(self) -> int:
        """
        Obtiene y actualiza el siguiente ID de paciente.
        
        Returns:
            Nuevo ID de paciente
        """
        contadores = self.cargar_contadores()
        nuevo_id = contadores.get('ultimo_id_paciente', 0) + 1
        contadores['ultimo_id_paciente'] = nuevo_id
        contadores['total_pacientes_historico'] = contadores.get('total_pacientes_historico', 0) + 1
        contadores['ultima_actualizacion'] = datetime.now().isoformat()
        self.guardar_contadores(contadores)
        return nuevo_id
    
    # ==================== CONFIGURACIÓN ====================
    
    def cargar_configuracion(self) -> Dict:
        """Carga la configuración del sistema."""
        return self.cargar_json(self.config_file)
    
    def obtener_horarios_atencion(self) -> Dict:
        """Obtiene los horarios de atención."""
        config = self.cargar_configuracion()
        return config.get('horario_atencion', {})
    
    def obtener_motivos_consulta(self) -> List[str]:
        """Obtiene los motivos de consulta disponibles."""
        config = self.cargar_configuracion()
        return config.get('motivos_consulta', [])
    
    def obtener_duracion_cita(self, motivo: str) -> int:
        """
        Obtiene la duración de una cita según el motivo.
        
        Args:
            motivo: Motivo de la consulta
            
        Returns:
            Duración en minutos
        """
        config = self.cargar_configuracion()
        duraciones = config.get('duraciones_cita', {})
        
        # Convertir motivo a key (ej: "Limpieza dental" -> "limpieza_dental")
        key = motivo.lower().replace(' ', '_').replace('(', '').replace(')', '')
        
        return duraciones.get(key, 30)  # Default: 30 minutos


# Singleton instance
_data_manager_instance = None


def get_data_manager(data_dir: Optional[Path] = None) -> DataManager:
    """
    Obtiene la instancia singleton del DataManager.
    
    Args:
        data_dir: Directorio de datos (solo en primera llamada)
        
    Returns:
        Instancia de DataManager
    """
    global _data_manager_instance
    
    if _data_manager_instance is None:
        if data_dir is None:
            from modules.config import Config
            data_dir = Config.DATA_DIR
        
        _data_manager_instance = DataManager(data_dir)
    
    return _data_manager_instance


__all__ = ['DataManager', 'get_data_manager']
