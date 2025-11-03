"""
Interfaz Gráfica de Chat de Voz
Sistema de citas con IA por voz
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
import threading
from typing import Optional

from modules.voice_handler import get_voice_handler
from modules.ia_assistant import get_ia_assistant
from modules.appointment_manager import get_appointment_manager
from modules.patient_manager import get_patient_manager
from modules.config import Config
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class ChatVozGUI:
    """
    Interfaz gráfica para el chat de voz.
    """
    
    def __init__(self, root: tk.Tk):
        """Inicializa la interfaz."""
        self.root = root
        self.root.title("🦷 Sistema de Citas - Chat de Voz")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Managers
        self.voice_handler = None
        self.ia_assistant = None
        self.appointment_manager = None
        self.patient_manager = None
        
        # Estado
        self.escuchando = False
        self.procesando = False
        self.conversacion_activa = False
        
        # UI
        self._crear_interfaz()
        self._inicializar_sistema()
        
        logger.info("ChatVozGUI inicializado")
    
    def _crear_interfaz(self):
        """Crea todos los elementos de la interfaz."""
        
        # ==================== HEADER ====================
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🦷 Clínica Dental - Asistente de Voz",
            font=("Segoe UI", 18, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # ==================== ESTADO ====================
        estado_frame = tk.Frame(self.root, bg="#ecf0f1", height=60)
        estado_frame.pack(fill=tk.X, padx=0, pady=0)
        estado_frame.pack_propagate(False)
        
        self.estado_label = tk.Label(
            estado_frame,
            text="🟢 Sistema Listo",
            font=("Segoe UI", 12, "bold"),
            bg="#ecf0f1",
            fg="#27ae60"
        )
        self.estado_label.pack(pady=15)
        
        # ==================== CONVERSACIÓN ====================
        conversacion_frame = tk.LabelFrame(
            self.root,
            text="💬 Conversación",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        )
        conversacion_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Text area con scroll
        self.conversacion_text = scrolledtext.ScrolledText(
            conversacion_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#f8f9fa",
            fg="#2c3e50",
            padx=10,
            pady=10,
            state=tk.DISABLED
        )
        self.conversacion_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tags para colores
        self.conversacion_text.tag_config("usuario", foreground="#2980b9", font=("Consolas", 10, "bold"))
        self.conversacion_text.tag_config("asistente", foreground="#27ae60", font=("Consolas", 10, "bold"))
        self.conversacion_text.tag_config("sistema", foreground="#e74c3c", font=("Consolas", 10, "italic"))
        self.conversacion_text.tag_config("exito", foreground="#27ae60", font=("Consolas", 10, "bold"))
        
        # ==================== CONTROLES ====================
        controles_frame = tk.Frame(self.root, bg="white", height=140)
        controles_frame.pack(fill=tk.X, padx=20, pady=10)
        controles_frame.pack_propagate(False)
        
        # Campo de texto para modo sin voz (Groq)
        texto_frame = tk.Frame(controles_frame, bg="white")
        texto_frame.pack(fill=tk.X, pady=(5, 5))
        
        self.entrada_texto = tk.Entry(
            texto_frame,
            font=("Segoe UI", 11),
            bg="#f8f9fa",
            fg="#2c3e50",
            relief=tk.SOLID,
            bd=1
        )
        self.entrada_texto.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.entrada_texto.bind("<Return>", self._enviar_texto)
        
        self.btn_enviar = tk.Button(
            texto_frame,
            text="📤 Enviar",
            font=("Segoe UI", 10, "bold"),
            bg="#27ae60",
            fg="white",
            command=lambda: self._enviar_texto(None),
            cursor="hand2",
            width=10
        )
        self.btn_enviar.pack(side=tk.RIGHT)
        
        # Botón principal (hablar)
        self.btn_hablar = tk.Button(
            controles_frame,
            text="🎤 Mantén Presionado para Hablar",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            activeforeground="white",
            relief=tk.RAISED,
            bd=3,
            cursor="hand2",
            height=2
        )
        self.btn_hablar.pack(fill=tk.X, pady=(5, 5))
        
        # Bind para presionar/soltar
        self.btn_hablar.bind("<ButtonPress-1>", self._iniciar_grabacion)
        self.btn_hablar.bind("<ButtonRelease-1>", self._detener_grabacion)
        
        # Frame para botones secundarios
        botones_frame = tk.Frame(controles_frame, bg="white")
        botones_frame.pack(fill=tk.X, pady=5)
        
        # Botón nueva conversación
        self.btn_nueva = tk.Button(
            botones_frame,
            text="🔄 Nueva Conversación",
            font=("Segoe UI", 10),
            bg="#95a5a6",
            fg="white",
            command=self._nueva_conversacion,
            cursor="hand2",
            width=20
        )
        self.btn_nueva.pack(side=tk.LEFT, padx=5)
        
        # Botón ver citas
        self.btn_ver_citas = tk.Button(
            botones_frame,
            text="📅 Ver Citas",
            font=("Segoe UI", 10),
            bg="#9b59b6",
            fg="white",
            command=self._abrir_panel_citas,
            cursor="hand2",
            width=20
        )
        self.btn_ver_citas.pack(side=tk.LEFT, padx=5)
        
        # Botón salir
        self.btn_salir = tk.Button(
            botones_frame,
            text="❌ Salir",
            font=("Segoe UI", 10),
            bg="#e74c3c",
            fg="white",
            command=self._salir,
            cursor="hand2",
            width=20
        )
        self.btn_salir.pack(side=tk.LEFT, padx=5)
        
        # ==================== FOOTER ====================
        footer_frame = tk.Frame(self.root, bg="#ecf0f1", height=30)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)
        
        footer_label = tk.Label(
            footer_frame,
            text="💡 Mantén presionado el botón azul mientras hablas, suelta cuando termines",
            font=("Segoe UI", 9),
            bg="#ecf0f1",
            fg="#7f8c8d"
        )
        footer_label.pack(pady=5)
    
    def _inicializar_sistema(self):
        """Inicializa los módulos del sistema."""
        try:
            self._agregar_mensaje_sistema("Inicializando sistema...")
            
            # Detectar modo (Google / Groq / OpenAI)
            if Config.USE_GOOGLE:
                logger.info("🎤 Modo GOOGLE GEMINI - Solo texto")
                self._agregar_mensaje_sistema(
                    "💬 MODO TEXTO ACTIVO\n"
                    "• Chat: Google Gemini (GRATIS ilimitado)\n"
                    "• Sin funciones de voz\n"
                    "Escribe tu mensaje en el campo de texto"
                )
                # NO cargar voice_handler - solo texto
                self.voice_handler = None
                self.btn_hablar.config(
                    text="💬 Usa el campo de texto abajo",
                    state=tk.DISABLED,
                    bg="#95a5a6"
                )
            elif Config.USE_GROQ:
                logger.info("🎤 Modo GROQ - Solo texto")
                self._agregar_mensaje_sistema(
                    "💬 MODO TEXTO ACTIVO\n"
                    "• Chat: Groq (GRATIS con límites)\n"
                    "• Sin funciones de voz\n"
                    "Escribe tu mensaje en el campo de texto"
                )
                # NO cargar voice_handler - solo texto
                self.voice_handler = None
                self.btn_hablar.config(
                    text="💬 Usa el campo de texto abajo",
                    state=tk.DISABLED,
                    bg="#95a5a6"
                )
            else:
                logger.info("🎤 Modo OpenAI - Con funciones de voz completas")
                # Cargar voice handler con voz completa
                self.voice_handler = get_voice_handler()
                if self.voice_handler:
                    self.voice_handler.solo_transcripcion = False
            
            # Cargar módulos (siempre necesarios)
            self.ia_assistant = get_ia_assistant()
            self.appointment_manager = get_appointment_manager()
            self.patient_manager = get_patient_manager()
            
            self._agregar_mensaje_sistema("✅ Sistema inicializado correctamente")
            self._actualizar_estado("🟢 Sistema Listo", "#27ae60")
            
            # Mensaje de bienvenida
            self._agregar_mensaje_asistente(
                "¡Hola! Soy tu asistente de voz para agendar citas dentales. "
                "Mantén presionado el botón azul y dime cómo puedo ayudarte."
            )
            
        except Exception as e:
            logger.error(f"Error al inicializar sistema: {e}")
            self._agregar_mensaje_sistema(f"❌ Error: {e}")
            self._actualizar_estado("🔴 Error en Sistema", "#e74c3c")
            messagebox.showerror("Error", f"No se pudo inicializar el sistema:\n{e}")
    
    # ==================== GRABACIÓN DE VOZ ====================
    
    def _iniciar_grabacion(self, event):
        """Inicia la grabación de audio."""
        if self.procesando:
            return
        
        self.escuchando = True
        self._actualizar_estado("🔴 Escuchando... (Suelta para procesar)", "#e74c3c")
        self.btn_hablar.config(bg="#e74c3c", text="🔴 Grabando... Suelta cuando termines")
        
        # Iniciar grabación en thread
        threading.Thread(target=self._grabar_audio, daemon=True).start()
    
    def _detener_grabacion(self, event):
        """Detiene la grabación y procesa el audio."""
        if not self.escuchando:
            return
        
        self.escuchando = False
        self._actualizar_estado("⏳ Procesando...", "#f39c12")
        self.btn_hablar.config(bg="#95a5a6", text="⏳ Procesando...", state=tk.DISABLED)
    
    def _enviar_texto(self, event):
        """Envía el mensaje escrito (modo sin voz - Groq)."""
        texto = self.entrada_texto.get().strip()
        
        if not texto:
            return
        
        # Limpiar entrada
        self.entrada_texto.delete(0, tk.END)
        
        # Agregar mensaje del usuario
        self._agregar_mensaje_usuario(texto)
        
        # Procesar mensaje
        self._procesar_mensaje(texto)
    
    def _grabar_audio(self):
        """Graba audio y lo procesa."""
        try:
            # Verificar que voice_handler exista
            if not self.voice_handler:
                self._agregar_mensaje_sistema("⚠️ Función de voz no disponible")
                self._resetear_boton()
                return
            
            # Esperar a que se suelte el botón
            import time
            while self.escuchando:
                time.sleep(0.1)
            
            # Transcribir
            self._actualizar_estado("🎧 Transcribiendo audio...", "#f39c12")
            texto = self.voice_handler.escuchar_y_transcribir()
            
            if texto:
                self._agregar_mensaje_usuario(texto)
                self._procesar_mensaje(texto)
            else:
                self._agregar_mensaje_sistema("No se detectó audio. Intenta de nuevo.")
                self._resetear_boton()
                
        except Exception as e:
            logger.error(f"Error en grabación: {e}")
            self._agregar_mensaje_sistema(f"❌ Error: {e}")
            self._resetear_boton()
    
    def _procesar_mensaje(self, texto: str):
        """Procesa el mensaje del usuario."""
        try:
            self.procesando = True
            self._actualizar_estado("🤖 Procesando con IA...", "#9b59b6")
            
            # Procesar con IA
            respuesta = self.ia_assistant.procesar_mensaje(texto)
            
            if respuesta:
                self._agregar_mensaje_asistente(respuesta)
                
                # Reproducir respuesta SOLO si hay voice_handler (modo OpenAI)
                if self.voice_handler:
                    self._actualizar_estado("🔊 Reproduciendo respuesta...", "#3498db")
                    self.voice_handler.hablar(respuesta)
                
                # Verificar si hay información de cita
                self._verificar_y_crear_cita()
            
            self.procesando = False
            self._resetear_boton()
            
        except Exception as e:
            logger.error(f"Error al procesar mensaje: {e}")
            self._agregar_mensaje_sistema(f"❌ Error: {e}")
            self.procesando = False
            self._resetear_boton()
    
    def _verificar_y_crear_cita(self):
        """Verifica si hay datos completos y crea la cita."""
        try:
            # Extraer información de la conversación
            info_cita = self.ia_assistant.extraer_informacion_cita()
            
            if not info_cita:
                return
            
            # Validar datos completos
            if not self.ia_assistant.validar_datos_completos(info_cita):
                return
            
            # Crear cita
            self._actualizar_estado("📝 Creando cita...", "#27ae60")
            
            exito, mensaje, id_cita = self.appointment_manager.crear_cita(info_cita)
            
            if exito:
                self._agregar_mensaje_exito(f"✅ {mensaje}")
                
                # Generar confirmación
                confirmacion = self.appointment_manager.generar_confirmacion_cita(id_cita)
                if confirmacion:
                    self._agregar_mensaje_asistente(confirmacion)
                    if self.voice_handler:  # Solo si hay voice_handler
                        self.voice_handler.hablar(confirmacion)
                
                # Reiniciar conversación
                self.ia_assistant.reiniciar_conversacion()
                
            else:
                self._agregar_mensaje_sistema(f"❌ {mensaje}")
                
        except Exception as e:
            logger.error(f"Error al crear cita: {e}")
    
    # ==================== UI HELPERS ====================
    
    def _agregar_mensaje_usuario(self, texto: str):
        """Agrega mensaje del usuario."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversacion_text.config(state=tk.NORMAL)
        self.conversacion_text.insert(tk.END, f"[{timestamp}] ", "sistema")
        self.conversacion_text.insert(tk.END, "Tú: ", "usuario")
        self.conversacion_text.insert(tk.END, f"{texto}\n\n")
        self.conversacion_text.see(tk.END)
        self.conversacion_text.config(state=tk.DISABLED)
    
    def _agregar_mensaje_asistente(self, texto: str):
        """Agrega mensaje del asistente."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversacion_text.config(state=tk.NORMAL)
        self.conversacion_text.insert(tk.END, f"[{timestamp}] ", "sistema")
        self.conversacion_text.insert(tk.END, "Asistente: ", "asistente")
        self.conversacion_text.insert(tk.END, f"{texto}\n\n")
        self.conversacion_text.see(tk.END)
        self.conversacion_text.config(state=tk.DISABLED)
    
    def _agregar_mensaje_sistema(self, texto: str):
        """Agrega mensaje del sistema."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversacion_text.config(state=tk.NORMAL)
        self.conversacion_text.insert(tk.END, f"[{timestamp}] ", "sistema")
        self.conversacion_text.insert(tk.END, f"[SISTEMA] {texto}\n", "sistema")
        self.conversacion_text.see(tk.END)
        self.conversacion_text.config(state=tk.DISABLED)
    
    def _agregar_mensaje_exito(self, texto: str):
        """Agrega mensaje de éxito."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.conversacion_text.config(state=tk.NORMAL)
        self.conversacion_text.insert(tk.END, f"[{timestamp}] ", "sistema")
        self.conversacion_text.insert(tk.END, f"{texto}\n\n", "exito")
        self.conversacion_text.see(tk.END)
        self.conversacion_text.config(state=tk.DISABLED)
    
    def _actualizar_estado(self, texto: str, color: str):
        """Actualiza el label de estado."""
        self.estado_label.config(text=texto, fg=color)
        self.root.update_idletasks()
    
    def _resetear_boton(self):
        """Resetea el botón de hablar."""
        self.btn_hablar.config(
            bg="#3498db",
            text="🎤 Mantén Presionado para Hablar",
            state=tk.NORMAL
        )
        self._actualizar_estado("🟢 Sistema Listo", "#27ae60")
    
    # ==================== ACCIONES ====================
    
    def _nueva_conversacion(self):
        """Inicia una nueva conversación."""
        try:
            if messagebox.askyesno("Nueva Conversación", "¿Deseas iniciar una nueva conversación?"):
                self.ia_assistant.reiniciar_conversacion()
                self.conversacion_text.config(state=tk.NORMAL)
                self.conversacion_text.delete(1.0, tk.END)
                self.conversacion_text.config(state=tk.DISABLED)
                self._agregar_mensaje_sistema("Conversación reiniciada")
                self._agregar_mensaje_asistente(
                    "¡Hola de nuevo! ¿En qué puedo ayudarte?"
                )
        except Exception as e:
            logger.error(f"Error al reiniciar conversación: {e}")
    
    def _abrir_panel_citas(self):
        """Abre el panel de citas."""
        try:
            from interface.panel_citas import PanelCitasWindow
            panel = PanelCitasWindow(self.root)
        except Exception as e:
            logger.error(f"Error al abrir panel de citas: {e}")
            messagebox.showerror("Error", f"No se pudo abrir el panel de citas:\n{e}")
    
    def _salir(self):
        """Cierra la aplicación."""
        if messagebox.askyesno("Salir", "¿Deseas salir de la aplicación?"):
            logger.info("Cerrando aplicación")
            self.root.quit()


def main():
    """Función principal."""
    root = tk.Tk()
    app = ChatVozGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
