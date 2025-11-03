"""
Módulo de Utilidades
Funciones auxiliares para validación, formateo y operaciones comunes.
"""

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


# ==================== VALIDACIÓN DE DATOS ====================

def validar_telefono(telefono: str) -> bool:
    """
    Valida que un teléfono tenga formato correcto (10 dígitos).
    
    Args:
        telefono: Número de teléfono a validar
        
    Returns:
        True si es válido
    """
    # Limpiar el teléfono (quitar espacios, guiones, paréntesis)
    telefono_limpio = re.sub(r'[^\d]', '', telefono)
    
    # Debe tener exactamente 10 dígitos
    return len(telefono_limpio) == 10 and telefono_limpio.isdigit()


def validar_email(email: str) -> bool:
    """
    Valida que un email tenga formato correcto.
    
    Args:
        email: Email a validar
        
    Returns:
        True si es válido
    """
    if not email:
        return True  # Email es opcional
    
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(patron, email))


def validar_fecha(fecha_str: str) -> Tuple[bool, Optional[datetime]]:
    """
    Valida que una fecha sea válida y no esté en el pasado.
    
    Args:
        fecha_str: Fecha en formato YYYY-MM-DD
        
    Returns:
        Tupla (es_valida, fecha_datetime)
    """
    try:
        # Intentar parsear la fecha
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
        
        # Verificar que no sea pasada
        hoy = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        if fecha < hoy:
            logger.warning(f"Fecha en el pasado: {fecha_str}")
            return False, None
        
        return True, fecha
        
    except ValueError:
        logger.warning(f"Formato de fecha inválido: {fecha_str}")
        return False, None


def validar_hora(hora_str: str) -> Tuple[bool, Optional[datetime]]:
    """
    Valida que una hora tenga formato correcto (HH:MM o HH:MM AM/PM).
    Convierte automáticamente formato 12h a 24h.
    
    Args:
        hora_str: Hora en formato HH:MM (24 horas) o HH:MM AM/PM (12 horas)
        
    Returns:
        Tupla (es_valida, hora_datetime)
    """
    try:
        # Intentar formato 24 horas primero
        hora = datetime.strptime(hora_str, '%H:%M')
        return True, hora
    except ValueError:
        try:
            # Intentar formato 12 horas con AM/PM
            hora = datetime.strptime(hora_str, '%I:%M %p')
            return True, hora
        except ValueError:
            try:
                # Intentar sin espacio: "10:00AM"
                hora = datetime.strptime(hora_str, '%I:%M%p')
                return True, hora
            except ValueError:
                logger.warning(f"Formato de hora inválido: {hora_str}")
                return False, None


def esta_en_horario_atencion(hora_str: str, dia_semana: str, horarios: dict) -> bool:
    """
    Verifica si una hora está dentro del horario de atención.
    
    Args:
        hora_str: Hora en formato HH:MM o HH:MM AM/PM
        dia_semana: Día de la semana (lunes, martes, etc.)
        horarios: Diccionario de horarios de atención
        
    Returns:
        True si está dentro del horario
    """
    # Obtener horario del día
    horario_dia = horarios.get(dia_semana.lower())
    
    if not horario_dia or not horario_dia.get('activo'):
        return False
    
    try:
        # Normalizar hora a formato 24h usando validar_hora
        valida, hora_obj = validar_hora(hora_str)
        if not valida:
            return False
        
        # Convertir a formato HH:MM para comparación
        hora_24h = hora_obj.strftime('%H:%M')
        hora = datetime.strptime(hora_24h, '%H:%M')
        
        inicio = datetime.strptime(horario_dia['inicio'], '%H:%M')
        fin = datetime.strptime(horario_dia['fin'], '%H:%M')
        
        # Verificar si está en el rango
        if not (inicio <= hora <= fin):
            return False
        
        # Verificar bloques de almuerzo
        for bloque in horario_dia.get('bloques_almuerzo', []):
            almuerzo_inicio = datetime.strptime(bloque['inicio'], '%H:%M')
            almuerzo_fin = datetime.strptime(bloque['fin'], '%H:%M')
            
            if almuerzo_inicio <= hora < almuerzo_fin:
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"Error al validar horario: {e}")
        return False


def es_dia_laboral(fecha: datetime, horarios: dict) -> bool:
    """
    Verifica si una fecha es día laboral.
    
    Args:
        fecha: Fecha a verificar
        horarios: Diccionario de horarios
        
    Returns:
        True si es día laboral
    """
    dias = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
    dia_nombre = dias[fecha.weekday()]
    
    horario_dia = horarios.get(dia_nombre, {})
    return horario_dia.get('activo', False)


# ==================== FORMATEO DE DATOS ====================

def formatear_telefono(telefono: str) -> str:
    """
    Formatea un teléfono a 10 dígitos sin formato.
    
    Args:
        telefono: Teléfono a formatear
        
    Returns:
        Teléfono formateado (solo números)
    """
    return re.sub(r'[^\d]', '', telefono)


def formatear_fecha_legible(fecha_str: str) -> str:
    """
    Formatea una fecha a formato legible.
    
    Args:
        fecha_str: Fecha en formato YYYY-MM-DD
        
    Returns:
        Fecha en formato "DD de Mes de YYYY"
    """
    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
        meses = [
            'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
            'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
        ]
        return f"{fecha.day} de {meses[fecha.month - 1]} de {fecha.year}"
    except:
        return fecha_str


def formatear_hora_legible(hora_str: str) -> str:
    """
    Formatea una hora a formato legible.
    
    Args:
        hora_str: Hora en formato HH:MM (24h)
        
    Returns:
        Hora en formato "HH:MM AM/PM"
    """
    try:
        hora = datetime.strptime(hora_str, '%H:%M')
        return hora.strftime('%I:%M %p')
    except:
        return hora_str


def obtener_dia_semana(fecha_str: str) -> str:
    """
    Obtiene el día de la semana de una fecha.
    
    Args:
        fecha_str: Fecha en formato YYYY-MM-DD
        
    Returns:
        Nombre del día en español (sin acentos para coincidir con configuracion.json)
    """
    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
        dias = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
        return dias[fecha.weekday()]
    except:
        return 'desconocido'


# ==================== GENERACIÓN DE DATOS ====================

def generar_id_unico(timestamp: bool = True) -> str:
    """
    Genera un ID único basado en timestamp.
    
    Args:
        timestamp: Si se debe incluir timestamp
        
    Returns:
        ID único
    """
    if timestamp:
        return datetime.now().strftime('%Y%m%d%H%M%S')
    else:
        import random
        return str(random.randint(100000, 999999))


def obtener_timestamp_actual() -> str:
    """
    Obtiene el timestamp actual en formato ISO.
    
    Returns:
        Timestamp en formato ISO 8601
    """
    return datetime.now().isoformat()


# ==================== CÁLCULOS DE FECHAS ====================

def calcular_fecha_futura(dias: int) -> str:
    """
    Calcula una fecha futura.
    
    Args:
        dias: Número de días a agregar
        
    Returns:
        Fecha en formato YYYY-MM-DD
    """
    fecha_futura = datetime.now() + timedelta(days=dias)
    return fecha_futura.strftime('%Y-%m-%d')


def calcular_diferencia_dias(fecha1_str: str, fecha2_str: str) -> int:
    """
    Calcula la diferencia en días entre dos fechas.
    
    Args:
        fecha1_str: Primera fecha (YYYY-MM-DD)
        fecha2_str: Segunda fecha (YYYY-MM-DD)
        
    Returns:
        Diferencia en días
    """
    try:
        fecha1 = datetime.strptime(fecha1_str, '%Y-%m-%d')
        fecha2 = datetime.strptime(fecha2_str, '%Y-%m-%d')
        diferencia = abs((fecha2 - fecha1).days)
        return diferencia
    except:
        return 0


def obtener_rango_horarios(hora_inicio: str, hora_fin: str, intervalo_minutos: int = 30) -> list:
    """
    Genera una lista de horarios entre hora inicio y fin.
    
    Args:
        hora_inicio: Hora de inicio (HH:MM)
        hora_fin: Hora de fin (HH:MM)
        intervalo_minutos: Intervalo entre horarios
        
    Returns:
        Lista de horarios
    """
    try:
        inicio = datetime.strptime(hora_inicio, '%H:%M')
        fin = datetime.strptime(hora_fin, '%H:%M')
        
        horarios = []
        actual = inicio
        
        while actual <= fin:
            horarios.append(actual.strftime('%H:%M'))
            actual += timedelta(minutes=intervalo_minutos)
        
        return horarios
        
    except Exception as e:
        logger.error(f"Error al generar horarios: {e}")
        return []


# ==================== PARSEO DE TEXTO ====================

def extraer_numero(texto: str) -> Optional[str]:
    """
    Extrae un número de teléfono de un texto.
    
    Args:
        texto: Texto que contiene el número
        
    Returns:
        Número encontrado o None
    """
    # Buscar secuencia de 10 dígitos
    match = re.search(r'\b\d{10}\b', texto.replace(' ', '').replace('-', ''))
    return match.group(0) if match else None


def limpiar_texto(texto: str) -> str:
    """
    Limpia un texto eliminando caracteres especiales.
    
    Args:
        texto: Texto a limpiar
        
    Returns:
        Texto limpio
    """
    # Eliminar múltiples espacios
    texto = re.sub(r'\s+', ' ', texto)
    # Eliminar espacios al inicio y final
    texto = texto.strip()
    return texto


def capitalizar_nombre(nombre: str) -> str:
    """
    Capitaliza correctamente un nombre.
    
    Args:
        nombre: Nombre a capitalizar
        
    Returns:
        Nombre capitalizado
    """
    # Capitalizar cada palabra
    palabras = nombre.lower().split()
    palabras_capitalizadas = [p.capitalize() for p in palabras]
    return ' '.join(palabras_capitalizadas)


# ==================== CONVERSIÓN DE DATOS ====================

def convertir_a_fecha_iso(fecha_str: str) -> Optional[str]:
    """
    Convierte diferentes formatos de fecha a ISO (YYYY-MM-DD).
    
    Args:
        fecha_str: Fecha en formato variable
        
    Returns:
        Fecha en formato ISO o None
    """
    formatos = [
        '%Y-%m-%d',      # 2025-11-15
        '%d/%m/%Y',      # 15/11/2025
        '%d-%m-%Y',      # 15-11-2025
        '%Y/%m/%d',      # 2025/11/15
    ]
    
    for formato in formatos:
        try:
            fecha = datetime.strptime(fecha_str, formato)
            return fecha.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    return None


def convertir_a_hora_24h(hora_str: str) -> Optional[str]:
    """
    Convierte hora a formato 24h (HH:MM).
    
    Args:
        hora_str: Hora en formato variable
        
    Returns:
        Hora en formato 24h o None
    """
    formatos = [
        '%H:%M',         # 15:30
        '%I:%M %p',      # 03:30 PM
        '%I:%M%p',       # 03:30PM
    ]
    
    for formato in formatos:
        try:
            hora = datetime.strptime(hora_str, formato)
            return hora.strftime('%H:%M')
        except ValueError:
            continue
    
    return None


__all__ = [
    'validar_telefono',
    'validar_email',
    'validar_fecha',
    'validar_hora',
    'esta_en_horario_atencion',
    'es_dia_laboral',
    'formatear_telefono',
    'formatear_fecha_legible',
    'formatear_hora_legible',
    'obtener_dia_semana',
    'generar_id_unico',
    'obtener_timestamp_actual',
    'calcular_fecha_futura',
    'calcular_diferencia_dias',
    'obtener_rango_horarios',
    'extraer_numero',
    'limpiar_texto',
    'capitalizar_nombre',
    'convertir_a_fecha_iso',
    'convertir_a_hora_24h',
]
