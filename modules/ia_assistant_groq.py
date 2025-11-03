"""
Módulo del Asistente de IA usando GROQ (GRATIS)
Compatible con el sistema original pero usando Groq en lugar de OpenAI
"""

import json
from typing import List, Dict, Optional, Any
from groq import Groq
from modules.config import Config
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class IAAssistant:
    """
    Asistente de IA para gestionar conversaciones usando Groq (GRATIS).
    """
    
    def __init__(self):
        """Inicializa el asistente de IA con Groq."""
        # Usar GROQ_API_KEY del .env
        self.client = Groq(api_key=Config.GROQ_API_KEY)
        
        # Modelo de Groq (GRATIS y muy rápido)
        self.model = "llama-3.3-70b-versatile"  # Excelente para conversación
        self.temperature = 0.7
        self.max_tokens = 1000
        
        # Historial de conversación
        self.historial = []
        
        # Sistema de prompts
        self.system_prompt = self._crear_system_prompt()
        
        # Inicializar conversación
        self._inicializar_conversacion()
        
        logger.info(f"✅ IAAssistant inicializado con GROQ (modelo: {self.model})")
    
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

INSTRUCCIONES IMPORTANTES:
- Sé amable, claro y conciso
- Habla en español de forma natural
- Haz preguntas una a la vez
- Confirma la información antes de proceder
- Si no entiendes algo, pide aclaración educadamente

INFORMACIÓN A RECOPILAR para nueva cita:
- Nombre completo del paciente
- Teléfono de contacto
- Fecha deseada (formato: DD/MM/YYYY)
- Hora deseada (formato: HH:MM)
- Motivo de la consulta

HORARIOS DE ATENCIÓN:
- Lunes a Viernes: 8:00 AM - 6:00 PM
- Sábados: 9:00 AM - 2:00 PM
- Domingos: Cerrado

DURACIÓN DE CITAS: 30 minutos por defecto

Mantén un tono profesional pero amigable. Usa emojis ocasionalmente para ser más cercano. 😊"""
    
    def _inicializar_conversacion(self) -> None:
        """Inicializa la conversación con el mensaje del sistema."""
        self.historial = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ]
        logger.debug("Conversación inicializada")
    
    def procesar_mensaje(self, mensaje_usuario: str) -> str:
        """
        Procesa un mensaje del usuario y genera una respuesta.
        
        Args:
            mensaje_usuario: Mensaje del usuario
            
        Returns:
            Respuesta del asistente
        """
        try:
            logger.info(f"📝 Usuario: {mensaje_usuario}")
            
            # Agregar mensaje del usuario al historial
            self.historial.append({
                "role": "user",
                "content": mensaje_usuario
            })
            
            # Llamar a Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.historial,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Extraer respuesta
            respuesta = response.choices[0].message.content
            
            # Agregar respuesta al historial
            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })
            
            logger.info(f"🤖 Asistente: {respuesta}")
            return respuesta
            
        except Exception as e:
            logger.error(f"Error al procesar mensaje: {e}")
            return "Lo siento, tuve un problema al procesar tu mensaje. ¿Podrías repetirlo?"
    
    def extraer_informacion_cita(self) -> Optional[Dict[str, Any]]:
        """
        Intenta extraer información estructurada de la cita desde la conversación.
        
        Returns:
            Diccionario con información de la cita o None si falta información
        """
        try:
            # Crear prompt para extraer información
            extraction_prompt = """Analiza la conversación anterior y extrae la siguiente información en formato JSON:

{
    "nombre_completo": "nombre del paciente",
    "telefono": "teléfono de contacto",
    "fecha": "DD/MM/YYYY",
    "hora": "HH:MM",
    "motivo": "motivo de la consulta"
}

Si falta algún dato, usa null para ese campo.
Responde SOLO con el JSON, sin texto adicional."""

            # Agregar prompt de extracción
            messages = self.historial + [
                {"role": "user", "content": extraction_prompt}
            ]
            
            # Llamar a Groq para extraer información
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.1,  # Baja temperatura para respuestas más consistentes
                max_tokens=500
            )
            
            # Extraer y parsear JSON
            json_text = response.choices[0].message.content
            
            # Limpiar respuesta (por si viene con markdown)
            json_text = json_text.strip()
            if json_text.startswith("```json"):
                json_text = json_text.replace("```json", "").replace("```", "").strip()
            elif json_text.startswith("```"):
                json_text = json_text.replace("```", "").strip()
            
            info = json.loads(json_text)
            
            # Verificar que tenga todos los campos necesarios
            campos_requeridos = ["nombre_completo", "telefono", "fecha", "hora", "motivo"]
            if all(info.get(campo) is not None for campo in campos_requeridos):
                logger.info(f"✅ Información extraída: {info}")
                return info
            else:
                logger.warning("Falta información en la extracción")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"Error al parsear JSON: {e}")
            return None
        except Exception as e:
            logger.error(f"Error al extraer información: {e}")
            return None
    
    def reiniciar_conversacion(self) -> None:
        """Reinicia la conversación."""
        self._inicializar_conversacion()
        logger.info("🔄 Conversación reiniciada")
    
    def obtener_historial(self) -> List[Dict[str, str]]:
        """
        Obtiene el historial de la conversación.
        
        Returns:
            Lista de mensajes
        """
        return self.historial.copy()
