"""
Módulo de Manejo de Voz (Voice Handler)
Gestiona la captura de audio, Speech-to-Text y Text-to-Speech usando OpenAI.
"""

import io
import os
import tempfile
from pathlib import Path
from typing import Optional
import sounddevice as sd
import scipy.io.wavfile as wavfile
import numpy as np
from openai import OpenAI
from modules.config import Config
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class VoiceHandler:
    """
    Clase para manejar todas las operaciones de voz del sistema.
    """
    
    def __init__(self):
        """Inicializa el manejador de voz."""
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.sample_rate = Config.AUDIO_SAMPLE_RATE
        self.channels = Config.AUDIO_CHANNELS
        self.duracion_maxima = Config.AUDIO_DURATION
        
        # Flag para modo híbrido (solo transcripción, sin TTS)
        self.solo_transcripcion = False
        
        # Verificar dispositivos de audio
        self._verificar_dispositivos()
        
        logger.info("VoiceHandler inicializado correctamente")
    
    def _verificar_dispositivos(self):
        """Verifica que haya dispositivos de audio disponibles."""
        try:
            dispositivos = sd.query_devices()
            entrada = sd.default.device[0]
            salida = sd.default.device[1]
            
            if entrada is None or salida is None:
                logger.warning("No se detectaron todos los dispositivos de audio")
            else:
                logger.info(f"Micrófono: {dispositivos[entrada]['name']}")
                logger.info(f"Altavoces: {dispositivos[salida]['name']}")
                
        except Exception as e:
            logger.error(f"Error al verificar dispositivos: {e}")
    
    # ==================== GRABACIÓN DE AUDIO ====================
    
    def grabar_audio(self, duracion: Optional[int] = None) -> Optional[bytes]:
        """
        Graba audio del micrófono.
        
        Args:
            duracion: Duración en segundos (None = usar default)
            
        Returns:
            Audio grabado en formato WAV (bytes) o None si falla
        """
        try:
            if duracion is None:
                duracion = self.duracion_maxima
            
            logger.info(f"🎤 Grabando audio ({duracion} segundos)...")
            
            # Grabar audio
            audio = sd.rec(
                int(duracion * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='int16'
            )
            sd.wait()  # Esperar a que termine la grabación
            
            logger.info("✅ Grabación completada")
            
            # Convertir a bytes (formato WAV)
            return self._audio_array_to_wav_bytes(audio)
            
        except Exception as e:
            logger.error(f"Error al grabar audio: {e}")
            return None
    
    def _audio_array_to_wav_bytes(self, audio_array: np.ndarray) -> bytes:
        """
        Convierte array de audio a bytes en formato WAV.
        
        Args:
            audio_array: Array de numpy con el audio
            
        Returns:
            Audio en formato WAV (bytes)
        """
        temp_path = None
        try:
            # Crear archivo temporal
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
            
            # Guardar como WAV (fuera del context manager)
            wavfile.write(temp_path, self.sample_rate, audio_array)
            
            # Leer bytes
            with open(temp_path, 'rb') as f:
                wav_bytes = f.read()
            
            return wav_bytes
            
        finally:
            # Eliminar archivo temporal si existe
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as e:
                    logger.warning(f"No se pudo eliminar archivo temporal: {e}")
    
    # ==================== SPEECH-TO-TEXT (Whisper) ====================
    
    def audio_a_texto(self, audio_bytes: bytes, idioma: str = 'es') -> Optional[str]:
        """
        Convierte audio a texto usando Whisper API.
        
        Args:
            audio_bytes: Audio en formato WAV (bytes)
            idioma: Código de idioma (default: español)
            
        Returns:
            Texto transcrito o None si falla
        """
        temp_path = None
        try:
            logger.info("🎧 Convirtiendo audio a texto (Whisper)...")
            
            # Crear archivo temporal
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
                temp_file.write(audio_bytes)
            
            # Transcribir con Whisper (archivo ya está cerrado)
            with open(temp_path, 'rb') as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model=Config.OPENAI_WHISPER_MODEL,
                    file=audio_file,
                    language=idioma
                )
            
            texto = transcript.text.strip()
            logger.info(f"✅ Texto transcrito: '{texto}'")
            
            return texto
            
        except Exception as e:
            logger.error(f"Error en Speech-to-Text: {e}")
            return None
            
        finally:
            # Eliminar archivo temporal si existe
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as e:
                    logger.warning(f"No se pudo eliminar archivo temporal: {e}")
    
    # ==================== TEXT-TO-SPEECH (TTS) ====================
    
    def texto_a_voz(self, texto: str, voz: Optional[str] = None) -> Optional[bytes]:
        """
        Convierte texto a voz usando OpenAI TTS.
        
        Args:
            texto: Texto a convertir
            voz: Voz a usar (default: configuración)
            
        Returns:
            Audio en formato MP3 (bytes) o None si falla
        """
        try:
            if not texto:
                logger.warning("Texto vacío, no se genera audio")
                return None
            
            if voz is None:
                voz = Config.OPENAI_TTS_VOICE
            
            logger.info(f"🔊 Convirtiendo texto a voz (TTS)...")
            logger.debug(f"Texto: '{texto[:50]}...'")
            
            # Generar audio con TTS
            response = self.client.audio.speech.create(
                model=Config.OPENAI_TTS_MODEL,
                voice=voz,
                input=texto
            )
            
            # Obtener bytes del audio
            audio_bytes = response.content
            
            logger.info(f"✅ Audio generado ({len(audio_bytes)} bytes)")
            
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Error en Text-to-Speech: {e}")
            return None
    
    # ==================== REPRODUCCIÓN DE AUDIO ====================
    
    def reproducir_audio(self, audio_bytes: bytes, formato: str = 'mp3') -> bool:
        """
        Reproduce audio desde bytes.
        
        Args:
            audio_bytes: Audio en bytes
            formato: Formato del audio ('mp3' o 'wav')
            
        Returns:
            True si se reprodujo exitosamente
        """
        temp_path = None
        try:
            logger.info("🔊 Reproduciendo audio...")
            
            # Crear archivo temporal
            sufijo = f'.{formato}'
            with tempfile.NamedTemporaryFile(suffix=sufijo, delete=False) as temp_file:
                temp_path = temp_file.name
                temp_file.write(audio_bytes)
            
            # Reproducir (archivo ya está cerrado)
            if formato == 'mp3':
                # Convertir MP3 a WAV para reproducir
                self._reproducir_mp3(temp_path)
            else:
                # Reproducir WAV directamente
                self._reproducir_wav(temp_path)
            
            logger.info("✅ Audio reproducido")
            return True
            
        except Exception as e:
            logger.error(f"Error al reproducir audio: {e}")
            return False
            
        finally:
            # Eliminar archivo temporal si existe
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as e:
                    logger.warning(f"No se pudo eliminar archivo temporal: {e}")
    
    def _reproducir_wav(self, ruta: str):
        """Reproduce un archivo WAV."""
        sample_rate, audio = wavfile.read(ruta)
        sd.play(audio, sample_rate)
        sd.wait()
    
    def _reproducir_mp3(self, ruta: str):
        """Reproduce un archivo MP3 (lo convierte a WAV primero)."""
        try:
            from pydub import AudioSegment
            from pydub.playback import play
            
            # Cargar MP3
            audio = AudioSegment.from_mp3(ruta)
            
            # Reproducir
            play(audio)
            
        except ImportError:
            logger.warning("pydub no disponible, reproducción MP3 limitada")
            # Fallback: guardar como WAV y reproducir
            import subprocess
            
            # Usar sounddevice para reproducir (requiere conversión manual)
            logger.info("Usando método alternativo para MP3")
    
    # ==================== FUNCIONES COMBINADAS ====================
    
    def escuchar_y_transcribir(self, duracion: Optional[int] = None) -> Optional[str]:
        """
        Graba audio y lo transcribe en un solo paso.
        
        Args:
            duracion: Duración de grabación en segundos
            
        Returns:
            Texto transcrito o None
        """
        # Grabar
        audio_bytes = self.grabar_audio(duracion)
        if not audio_bytes:
            return None
        
        # Transcribir
        texto = self.audio_a_texto(audio_bytes)
        return texto
    
    def hablar(self, texto: str) -> bool:
        """
        Convierte texto a voz y lo reproduce.
        
        Args:
            texto: Texto a decir
            
        Returns:
            True si se reprodujo exitosamente
        """
        # Si está en modo solo transcripción, no sintetizar voz
        if self.solo_transcripcion:
            logger.info("Modo solo transcripción - Sin síntesis de voz")
            return True
        
        # Generar audio
        audio_bytes = self.texto_a_voz(texto)
        if not audio_bytes:
            return False
        
        # Reproducir
        return self.reproducir_audio(audio_bytes, formato='mp3')
    
    def conversacion_voz(self, duracion_escucha: Optional[int] = None) -> tuple:
        """
        Realiza un ciclo completo: escuchar -> procesar -> hablar.
        
        Args:
            duracion_escucha: Duración de escucha en segundos
            
        Returns:
            Tupla (texto_usuario, exito)
        """
        # Escuchar al usuario
        texto_usuario = self.escuchar_y_transcribir(duracion_escucha)
        
        if texto_usuario:
            return texto_usuario, True
        else:
            return None, False


# Singleton instance
_voice_handler_instance = None


def get_voice_handler() -> VoiceHandler:
    """
    Obtiene la instancia singleton del VoiceHandler.
    
    Returns:
        Instancia de VoiceHandler
    """
    global _voice_handler_instance
    
    if _voice_handler_instance is None:
        _voice_handler_instance = VoiceHandler()
    
    return _voice_handler_instance


__all__ = ['VoiceHandler', 'get_voice_handler']
