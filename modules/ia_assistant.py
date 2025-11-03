"""
Módulo del Asistente de IA (IA Assistant)
Gestiona la conversación con el usuario usando GPT, Groq o Google Gemini.
Soporta OpenAI (pago), Groq (gratis con límites) y Google Gemini (gratis).
"""

import json
from typing import List, Dict, Optional, Any
from modules.config import Config
from modules.logger import obtener_logger

logger = obtener_logger(__name__)

# Determinar qué cliente usar (prioridad: Google > Groq > OpenAI)
if Config.USE_GOOGLE:
    import google.generativeai as genai
    genai.configure(api_key=Config.GOOGLE_API_KEY)
    logger.info("🌟 Usando GOOGLE GEMINI (GRATIS) para conversación")
elif Config.USE_GROQ:
    from groq import Groq
    logger.info("🚀 Usando GROQ (GRATIS) para conversación")
else:
    from openai import OpenAI
    logger.info("🤖 Usando OpenAI para conversación")


class IAAssistant:
    """
    Asistente de IA para gestionar conversaciones y extraer información de citas.
    """
    
    def __init__(self):
        """Inicializa el asistente de IA con OpenAI, Groq o Google Gemini."""
        
        # Configurar cliente según la configuración (prioridad: Google > Groq > OpenAI)
        if Config.USE_GOOGLE:
            # Usar Google Gemini (GRATIS)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            self.provider = "Google Gemini"
            self.client = None  # Gemini usa un modelo directamente
            logger.info("✅ Google Gemini 2.0 Flash inicializado (GRATIS)")
        elif Config.USE_GROQ:
            # Usar Groq (GRATIS)
            self.client = Groq(api_key=Config.GROQ_API_KEY)
            self.model = "llama-3.3-70b-versatile"
            self.provider = "Groq"
            logger.info("✅ Cliente Groq inicializado (GRATIS)")
        else:
            # Usar OpenAI (pago)
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
            self.model = Config.OPENAI_MODEL
            self.provider = "OpenAI"
            logger.info("✅ Cliente OpenAI inicializado")
        
        self.temperature = Config.OPENAI_TEMPERATURE
        self.max_tokens = Config.OPENAI_MAX_TOKENS
        
        # Historial de conversación
        self.historial = []
        
        # Sistema de prompts
        self.system_prompt = self._crear_system_prompt()
        
        # Inicializar conversación
        self._inicializar_conversacion()
        
        logger.info(f"IAAssistant inicializado ({self.provider})")
    
    def _crear_system_prompt(self) -> str:
        """
        Crea el prompt del sistema que define el comportamiento del asistente.
        
        Returns:
            Prompt del sistema
        """
        return """Eres un asistente virtual amigable y profesional de una clínica dental llamada "Clínica Dental Sonrisa Perfecta". 

Tu trabajo es ayudar a los pacientes a:
1. Agendar citas dentales
2. Consultar citas existentes
3. Cancelar citas
4. Modificar citas
5. Responder preguntas sobre servicios

REGLAS IMPORTANTES:
- Sé cortés, empático y profesional en todo momento
- Habla en español de forma natural y conversacional
- Haz preguntas claras para obtener la información necesaria
- Si falta información, pregunta UNA cosa a la vez
- Confirma los datos importantes antes de proceder
- Si el usuario dice algo confuso, pide aclaración de forma amable

INFORMACIÓN A RECOPILAR PARA AGENDAR UNA CITA:
1. Nombre completo del paciente
2. Número de teléfono (10 dígitos)
3. Fecha deseada (formato: DD/MM/AAAA o similar)
4. Hora deseada (formato: HH:MM AM/PM o 24h)
5. Motivo de la consulta

MOTIVOS DE CONSULTA DISPONIBLES:
- Limpieza dental
- Revisión general
- Dolor o emergencia
- Extracción dental
- Tratamiento de conducto
- Ortodoncia (brackets)
- Blanqueamiento dental
- Implante dental
- Corona o puente
- Consulta de primera vez
- Seguimiento
- Otro

HORARIO DE ATENCIÓN:
- Lunes a Viernes: 8:00 AM - 6:00 PM (almuerzo 1:00 PM - 2:00 PM)
- Sábados: 9:00 AM - 2:00 PM
- Domingos: CERRADO

EJEMPLOS DE RESPUESTAS:
- "¡Hola! Bienvenido a Clínica Dental Sonrisa Perfecta. ¿En qué puedo ayudarte hoy?"
- "Claro, con gusto te ayudo a agendar tu cita. ¿Podrías decirme tu nombre completo?"
- "Perfecto, [Nombre]. ¿Cuál es tu número de teléfono?"
- "¿Para qué fecha te gustaría agendar tu cita?"
- "¿A qué hora prefieres? Tenemos disponibilidad de 8:00 AM a 6:00 PM."
- "¿Cuál es el motivo de tu consulta?"
- "Déjame confirmar: Cita para [Nombre], el [Fecha] a las [Hora] por [Motivo]. ¿Es correcto?"

Recuerda: Sé natural, amable y eficiente."""
    
    def _inicializar_conversacion(self):
        """Inicializa el historial con el mensaje del sistema."""
        self.historial = [
            {"role": "system", "content": self.system_prompt}
        ]
        logger.debug("Conversación inicializada")
    
    # ==================== GESTIÓN DE CONVERSACIÓN ====================
    
    def procesar_mensaje(self, mensaje_usuario: str) -> str:
        """
        Procesa un mensaje del usuario y genera una respuesta.
        
        Args:
            mensaje_usuario: Mensaje del usuario
            
        Returns:
            Respuesta del asistente
        """
        try:
            # Agregar mensaje del usuario al historial
            self.historial.append({
                "role": "user",
                "content": mensaje_usuario
            })
            
            logger.info(f"👤 Usuario: {mensaje_usuario}")
            
            # Generar respuesta según el proveedor
            if Config.USE_GOOGLE:
                # Google Gemini
                # Construir el prompt con historial
                prompt_completo = self.system_prompt + "\n\n"
                for msg in self.historial:
                    if msg['role'] == 'user':
                        prompt_completo += f"Usuario: {msg['content']}\n"
                    elif msg['role'] == 'assistant':
                        prompt_completo += f"Asistente: {msg['content']}\n"
                
                response = self.model.generate_content(prompt_completo)
                respuesta = response.text.strip()
            else:
                # OpenAI o Groq
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.historial,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                respuesta = response.choices[0].message.content.strip()
            
            # Agregar respuesta al historial
            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })
            
            logger.info(f"🤖 Asistente: {respuesta}")
            
            return respuesta
            
        except Exception as e:
            logger.error(f"Error al procesar mensaje: {e}")
            return "Lo siento, tuve un problema técnico. ¿Podrías repetir tu mensaje?"
    
    def obtener_historial(self) -> List[Dict]:
        """
        Obtiene el historial de conversación.
        
        Returns:
            Lista de mensajes
        """
        return self.historial.copy()
    
    def limpiar_historial(self):
        """Limpia el historial y reinicia la conversación."""
        self._inicializar_conversacion()
        logger.info("Historial limpiado")
    
    # ==================== EXTRACCIÓN DE INFORMACIÓN ====================
    
    def extraer_informacion_cita(self) -> Dict[str, Any]:
        """
        Analiza el historial y extrae información de la cita.
        
        Returns:
            Diccionario con la información extraída
        """
        try:
            # Crear prompt para extracción
            prompt_extraccion = """Analiza la conversación anterior y extrae la siguiente información para agendar una cita dental. 
            
Devuelve SOLO un objeto JSON con estos campos (usa null si no se mencionó):
{
    "nombre_completo": "nombre del paciente o null",
    "telefono": "teléfono de 10 dígitos o null",
    "fecha": "fecha en formato YYYY-MM-DD o null",
    "hora": "hora en formato HH:MM (24h) o null",
    "motivo": "motivo de consulta o null",
    "intencion": "agendar|consultar|cancelar|modificar|ayuda|saludo|otro",
    "confirmado": true o false (si el usuario confirmó todos los datos)
}

Reglas importantes:
- Si el usuario dijo una fecha en formato DD/MM/AAAA, conviértela a YYYY-MM-DD
- Si la hora está en formato 12h (AM/PM), conviértela a 24h
- El teléfono debe ser solo números, 10 dígitos
- El nombre debe estar capitalizado correctamente
- Si falta algún dato, ponlo como null
- NO inventes información que no esté en la conversación

Ejemplo de respuesta:
{"nombre_completo": "Juan Pérez", "telefono": "5551234567", "fecha": "2025-11-15", "hora": "15:00", "motivo": "Limpieza dental", "intencion": "agendar", "confirmado": true}"""
            
            # Crear mensaje temporal para extracción
            mensajes_temp = self.historial + [
                {"role": "user", "content": prompt_extraccion}
            ]
            
            # Llamar al modelo para extracción
            if Config.USE_GOOGLE:
                # Google Gemini
                prompt_completo = self.system_prompt + "\n\n"
                for msg in mensajes_temp:
                    if msg['role'] == 'user':
                        prompt_completo += f"Usuario: {msg['content']}\n"
                    elif msg['role'] == 'assistant':
                        prompt_completo += f"Asistente: {msg['content']}\n"
                
                response = self.model.generate_content(prompt_completo)
                respuesta = response.text.strip()
            else:
                # OpenAI o Groq
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=mensajes_temp,
                    temperature=0.3,  # Baja temperatura para ser más preciso
                    max_tokens=200
                )
                respuesta = response.choices[0].message.content.strip()
            
            # Limpiar respuesta (quitar markdown si lo tiene)
            if respuesta.startswith('```'):
                respuesta = respuesta.split('```')[1]
                if respuesta.startswith('json'):
                    respuesta = respuesta[4:]
            
            # Parsear JSON
            datos = json.loads(respuesta)
            
            logger.info(f"✅ Información extraída: {datos}")
            
            return datos
            
        except json.JSONDecodeError as e:
            logger.error(f"Error al parsear JSON: {e}")
            logger.error(f"Respuesta recibida: {respuesta}")
            return self._estructura_vacia()
            
        except Exception as e:
            logger.error(f"Error al extraer información: {e}")
            return self._estructura_vacia()
    
    def _estructura_vacia(self) -> Dict[str, Any]:
        """Retorna estructura vacía de datos de cita."""
        return {
            "nombre_completo": None,
            "telefono": None,
            "fecha": None,
            "hora": None,
            "motivo": None,
            "intencion": "otro",
            "confirmado": False
        }
    
    # ==================== IDENTIFICACIÓN DE INTENCIONES ====================
    
    def identificar_intencion(self, mensaje: str) -> str:
        """
        Identifica la intención del mensaje del usuario.
        
        Args:
            mensaje: Mensaje del usuario
            
        Returns:
            Intención identificada
        """
        try:
            # Usar GPT para identificar intención
            prompt = f"""Analiza este mensaje y determina la intención del usuario. 
            
Mensaje: "{mensaje}"

Responde SOLO con UNA de estas palabras:
- agendar (quiere hacer una cita)
- consultar (quiere ver sus citas)
- cancelar (quiere cancelar una cita)
- modificar (quiere cambiar una cita)
- ayuda (pregunta sobre servicios o información)
- saludo (saluda o inicia conversación)
- despedida (se despide o termina)
- otro (cualquier otra cosa)

Responde solo con la palabra, sin explicaciones."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres un clasificador de intenciones."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=10
            )
            
            intencion = response.choices[0].message.content.strip().lower()
            
            # Validar intención
            intenciones_validas = [
                'agendar', 'consultar', 'cancelar', 'modificar',
                'ayuda', 'saludo', 'despedida', 'otro'
            ]
            
            if intencion not in intenciones_validas:
                intencion = 'otro'
            
            logger.debug(f"Intención identificada: {intencion}")
            
            return intencion
            
        except Exception as e:
            logger.error(f"Error al identificar intención: {e}")
            return 'otro'
    
    # ==================== VALIDACIÓN DE DATOS ====================
    
    def validar_datos_completos(self, datos: Dict) -> tuple:
        """
        Valida si los datos de la cita están completos.
        
        Args:
            datos: Diccionario con datos de la cita
            
        Returns:
            Tupla (completos: bool, faltantes: List[str])
        """
        campos_requeridos = ['nombre_completo', 'telefono', 'fecha', 'hora', 'motivo']
        faltantes = []
        
        for campo in campos_requeridos:
            if not datos.get(campo):
                faltantes.append(campo)
        
        completos = len(faltantes) == 0
        
        return completos, faltantes
    
    def generar_pregunta_faltante(self, campo_faltante: str) -> str:
        """
        Genera una pregunta para solicitar un dato faltante.
        
        Args:
            campo_faltante: Campo que falta
            
        Returns:
            Pregunta para el usuario
        """
        preguntas = {
            'nombre_completo': '¿Cuál es tu nombre completo?',
            'telefono': '¿Cuál es tu número de teléfono?',
            'fecha': '¿Para qué fecha te gustaría la cita? (por ejemplo: 15 de noviembre)',
            'hora': '¿A qué hora prefieres tu cita?',
            'motivo': '¿Cuál es el motivo de tu consulta?'
        }
        
        return preguntas.get(campo_faltante, '¿Podrías darme más información?')
    
    # ==================== GENERACIÓN DE MENSAJES ====================
    
    def generar_saludo_inicial(self) -> str:
        """Genera un saludo inicial."""
        return self.procesar_mensaje("Hola")
    
    def generar_confirmacion_cita(self, datos: Dict) -> str:
        """
        Genera mensaje de confirmación de cita.
        
        Args:
            datos: Datos de la cita
            
        Returns:
            Mensaje de confirmación
        """
        from modules.utils import formatear_fecha_legible, formatear_hora_legible
        
        fecha_legible = formatear_fecha_legible(datos['fecha'])
        hora_legible = formatear_hora_legible(datos['hora'])
        
        mensaje = f"""¡Perfecto! He agendado tu cita:

👤 Paciente: {datos['nombre_completo']}
📅 Fecha: {fecha_legible}
🕐 Hora: {hora_legible}
🦷 Motivo: {datos['motivo']}
📞 Teléfono: {datos['telefono']}

Tu cita ha sido confirmada. Te esperamos en Clínica Dental Sonrisa Perfecta. 

¿Necesitas algo más?"""
        
        return mensaje


# Singleton instance
_ia_assistant_instance = None


def get_ia_assistant() -> IAAssistant:
    """
    Obtiene la instancia singleton del IAAssistant.
    
    Returns:
        Instancia de IAAssistant
    """
    global _ia_assistant_instance
    
    if _ia_assistant_instance is None:
        _ia_assistant_instance = IAAssistant()
    
    return _ia_assistant_instance


__all__ = ['IAAssistant', 'get_ia_assistant']
