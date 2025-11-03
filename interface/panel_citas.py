"""
Panel de Administración de Citas
Visualización y gestión de citas
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from typing import List, Dict

from modules.appointment_manager import get_appointment_manager
from modules.patient_manager import get_patient_manager
from modules.utils import formatear_fecha_legible
from modules.logger import obtener_logger

logger = obtener_logger(__name__)


class PanelCitasWindow:
    """
    Ventana para visualizar y gestionar citas.
    """
    
    def __init__(self, parent):
        """Inicializa la ventana."""
        self.window = tk.Toplevel(parent)
        self.window.title("📅 Panel de Citas")
        self.window.geometry("1200x700")
        self.window.resizable(True, True)
        
        # Managers
        self.appointment_manager = get_appointment_manager()
        self.patient_manager = get_patient_manager()
        
        # Estado
        self.filtro_estado = "todas"
        self.filtro_fecha = "todas"
        
        # UI
        self._crear_interfaz()
        self._cargar_citas()
        
        logger.info("PanelCitasWindow inicializado")
    
    def _crear_interfaz(self):
        """Crea la interfaz."""
        
        # ==================== HEADER ====================
        header_frame = tk.Frame(self.window, bg="#2c3e50", height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title = tk.Label(
            header_frame,
            text="📅 Administración de Citas",
            font=("Segoe UI", 16, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title.pack(pady=20)
        
        # ==================== FILTROS ====================
        filtros_frame = tk.LabelFrame(
            self.window,
            text="🔍 Filtros",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        )
        filtros_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Frame interno
        filtros_inner = tk.Frame(filtros_frame, bg="white")
        filtros_inner.pack(fill=tk.X, padx=10, pady=10)
        
        # Filtro por estado
        tk.Label(
            filtros_inner,
            text="Estado:",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(side=tk.LEFT, padx=5)
        
        self.combo_estado = ttk.Combobox(
            filtros_inner,
            values=["Todas", "Confirmada", "Pendiente", "Completada", "Cancelada"],
            state="readonly",
            width=15
        )
        self.combo_estado.set("Todas")
        self.combo_estado.pack(side=tk.LEFT, padx=5)
        self.combo_estado.bind("<<ComboboxSelected>>", lambda e: self._cargar_citas())
        
        # Filtro por fecha
        tk.Label(
            filtros_inner,
            text="Fecha:",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(side=tk.LEFT, padx=(20, 5))
        
        self.combo_fecha = ttk.Combobox(
            filtros_inner,
            values=["Todas", "Hoy", "Esta Semana", "Este Mes", "Futuras"],
            state="readonly",
            width=15
        )
        self.combo_fecha.set("Futuras")
        self.combo_fecha.pack(side=tk.LEFT, padx=5)
        self.combo_fecha.bind("<<ComboboxSelected>>", lambda e: self._cargar_citas())
        
        # Botón buscar
        tk.Button(
            filtros_inner,
            text="🔄 Actualizar",
            font=("Segoe UI", 9),
            bg="#3498db",
            fg="white",
            command=self._cargar_citas,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=20)
        
        # Label contador
        self.label_contador = tk.Label(
            filtros_inner,
            text="0 citas",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#27ae60"
        )
        self.label_contador.pack(side=tk.RIGHT, padx=10)
        
        # ==================== TABLA ====================
        tabla_frame = tk.Frame(self.window, bg="white")
        tabla_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(tabla_frame, orient=tk.VERTICAL)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        scroll_x = ttk.Scrollbar(tabla_frame, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Treeview
        columnas = ("ID", "Fecha", "Hora", "Paciente", "Teléfono", "Motivo", "Estado")
        
        self.tree = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
            selectmode="browse"
        )
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Configurar columnas
        self.tree.heading("ID", text="ID")
        self.tree.heading("Fecha", text="Fecha")
        self.tree.heading("Hora", text="Hora")
        self.tree.heading("Paciente", text="Paciente")
        self.tree.heading("Teléfono", text="Teléfono")
        self.tree.heading("Motivo", text="Motivo")
        self.tree.heading("Estado", text="Estado")
        
        self.tree.column("ID", width=50, anchor=tk.CENTER)
        self.tree.column("Fecha", width=120, anchor=tk.CENTER)
        self.tree.column("Hora", width=80, anchor=tk.CENTER)
        self.tree.column("Paciente", width=200, anchor=tk.W)
        self.tree.column("Teléfono", width=120, anchor=tk.CENTER)
        self.tree.column("Motivo", width=200, anchor=tk.W)
        self.tree.column("Estado", width=100, anchor=tk.CENTER)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Tags para colores
        self.tree.tag_configure("confirmada", background="#d5f4e6")
        self.tree.tag_configure("pendiente", background="#fff3cd")
        self.tree.tag_configure("completada", background="#d1ecf1")
        self.tree.tag_configure("cancelada", background="#f8d7da")
        
        # Bind doble click
        self.tree.bind("<Double-1>", self._ver_detalle_cita)
        
        # ==================== BOTONES ====================
        botones_frame = tk.Frame(self.window, bg="white", height=60)
        botones_frame.pack(fill=tk.X, padx=20, pady=10)
        botones_frame.pack_propagate(False)
        
        tk.Button(
            botones_frame,
            text="👁️ Ver Detalle",
            font=("Segoe UI", 10),
            bg="#3498db",
            fg="white",
            command=self._ver_detalle_cita,
            cursor="hand2",
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            botones_frame,
            text="✏️ Modificar",
            font=("Segoe UI", 10),
            bg="#f39c12",
            fg="white",
            command=self._modificar_cita,
            cursor="hand2",
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            botones_frame,
            text="❌ Cancelar",
            font=("Segoe UI", 10),
            bg="#e74c3c",
            fg="white",
            command=self._cancelar_cita,
            cursor="hand2",
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            botones_frame,
            text="📊 Estadísticas",
            font=("Segoe UI", 10),
            bg="#9b59b6",
            fg="white",
            command=self._ver_estadisticas,
            cursor="hand2",
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            botones_frame,
            text="🔙 Cerrar",
            font=("Segoe UI", 10),
            bg="#95a5a6",
            fg="white",
            command=self.window.destroy,
            cursor="hand2",
            width=15
        ).pack(side=tk.RIGHT, padx=5)
    
    # ==================== CARGAR DATOS ====================
    
    def _cargar_citas(self):
        """Carga las citas según los filtros."""
        try:
            # Limpiar tabla
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Obtener citas
            citas = self._aplicar_filtros()
            
            # Ordenar por fecha y hora
            citas.sort(key=lambda x: (x['fecha'], x['hora']))
            
            # Agregar a tabla
            for cita in citas:
                fecha_legible = formatear_fecha_legible(cita['fecha'])
                
                valores = (
                    cita['id'],
                    fecha_legible,
                    cita['hora'],
                    cita.get('nombre_paciente', cita.get('paciente_nombre', 'N/A')),
                    cita.get('telefono', cita.get('paciente_telefono', 'N/A')),
                    cita.get('motivo', cita.get('motivo_consulta', 'N/A')),
                    cita['estado'].capitalize()
                )
                
                tag = cita['estado'].lower()
                self.tree.insert("", tk.END, values=valores, tags=(tag,))
            
            # Actualizar contador
            self.label_contador.config(text=f"{len(citas)} citas")
            
            logger.debug(f"Cargadas {len(citas)} citas")
            
        except Exception as e:
            logger.error(f"Error al cargar citas: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar las citas:\n{e}")
    
    def _aplicar_filtros(self) -> List[Dict]:
        """Aplica los filtros seleccionados."""
        # Obtener todas las citas
        from modules.data_manager import get_data_manager
        data_manager = get_data_manager()
        citas = data_manager.cargar_citas()
        
        # Filtrar por estado
        estado = self.combo_estado.get().lower()
        if estado != "todas":
            citas = [c for c in citas if c['estado'].lower() == estado]
        
        # Filtrar por fecha
        fecha_filtro = self.combo_fecha.get()
        hoy = datetime.now().date()
        
        if fecha_filtro == "Hoy":
            citas = [c for c in citas if c['fecha'] == hoy.isoformat()]
        elif fecha_filtro == "Esta Semana":
            fin_semana = hoy + timedelta(days=7)
            citas = [c for c in citas if hoy.isoformat() <= c['fecha'] <= fin_semana.isoformat()]
        elif fecha_filtro == "Este Mes":
            fin_mes = hoy + timedelta(days=30)
            citas = [c for c in citas if hoy.isoformat() <= c['fecha'] <= fin_mes.isoformat()]
        elif fecha_filtro == "Futuras":
            citas = [c for c in citas if c['fecha'] >= hoy.isoformat()]
        
        return citas
    
    # ==================== ACCIONES ====================
    
    def _ver_detalle_cita(self, event=None):
        """Muestra el detalle de una cita."""
        try:
            seleccion = self.tree.selection()
            if not seleccion:
                messagebox.showwarning("Advertencia", "Selecciona una cita primero")
                return
            
            # Obtener ID
            valores = self.tree.item(seleccion[0], "values")
            id_cita = int(valores[0])
            
            # Buscar cita
            from modules.data_manager import get_data_manager
            citas = get_data_manager().cargar_citas()
            cita = next((c for c in citas if c['id'] == id_cita), None)
            
            if not cita:
                messagebox.showerror("Error", "Cita no encontrada")
                return
            
            # Mostrar ventana de detalle
            DetalleCitaWindow(self.window, cita)
            
        except Exception as e:
            logger.error(f"Error al ver detalle: {e}")
            messagebox.showerror("Error", f"No se pudo mostrar el detalle:\n{e}")
    
    def _modificar_cita(self):
        """Modifica una cita."""
        messagebox.showinfo("Próximamente", "Función de modificación en desarrollo")
    
    def _cancelar_cita(self):
        """Cancela una cita."""
        try:
            seleccion = self.tree.selection()
            if not seleccion:
                messagebox.showwarning("Advertencia", "Selecciona una cita primero")
                return
            
            # Obtener ID
            valores = self.tree.item(seleccion[0], "values")
            id_cita = int(valores[0])
            
            # Confirmar
            if not messagebox.askyesno("Confirmar", f"¿Deseas cancelar la cita #{id_cita}?"):
                return
            
            # Pedir motivo
            motivo = tk.simpledialog.askstring(
                "Motivo de Cancelación",
                "Ingresa el motivo de la cancelación:",
                parent=self.window
            )
            
            if not motivo:
                return
            
            # Cancelar cita
            exito, mensaje = self.appointment_manager.cancelar_cita(id_cita, motivo)
            
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                self._cargar_citas()
            else:
                messagebox.showerror("Error", mensaje)
                
        except Exception as e:
            logger.error(f"Error al cancelar cita: {e}")
            messagebox.showerror("Error", f"No se pudo cancelar la cita:\n{e}")
    
    def _ver_estadisticas(self):
        """Muestra estadísticas."""
        try:
            EstadisticasWindow(self.window)
        except Exception as e:
            logger.error(f"Error al mostrar estadísticas: {e}")
            messagebox.showerror("Error", f"No se pudieron cargar las estadísticas:\n{e}")


class DetalleCitaWindow:
    """Ventana de detalle de una cita."""
    
    def __init__(self, parent, cita: Dict):
        """Inicializa la ventana."""
        self.window = tk.Toplevel(parent)
        self.window.title(f"📋 Detalle de Cita #{cita['id']}")
        self.window.geometry("600x700")
        self.window.resizable(False, False)
        
        self.cita = cita
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz de detalle."""
        # Header
        header = tk.Frame(self.window, bg="#2c3e50", height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text=f"📋 Cita #{self.cita['id']}",
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(pady=15)
        
        # Contenido
        contenido = tk.Frame(self.window, bg="white")
        contenido.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Información
        info = [
            ("📅 Fecha:", formatear_fecha_legible(self.cita['fecha'])),
            ("🕐 Hora:", self.cita['hora']),
            ("⏱️ Duración:", f"{self.cita.get('duracion_minutos', self.cita.get('duracion', 30))} minutos"),
            ("👤 Paciente:", self.cita.get('nombre_paciente', self.cita.get('paciente_nombre', 'N/A'))),
            ("📞 Teléfono:", self.cita.get('telefono', self.cita.get('paciente_telefono', 'N/A'))),
            ("✉️ Email:", self.cita.get('email', self.cita.get('paciente_email', 'N/A'))),
            ("🦷 Motivo:", self.cita.get('motivo', self.cita.get('motivo_consulta', 'N/A'))),
            ("📝 Estado:", self.cita['estado'].capitalize()),
            ("📅 Creada:", self.cita.get('fecha_creacion', 'N/A')),
        ]
        
        for i, (label, valor) in enumerate(info):
            frame = tk.Frame(contenido, bg="white")
            frame.pack(fill=tk.X, pady=5)
            
            tk.Label(
                frame,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                anchor="w",
                width=15
            ).pack(side=tk.LEFT)
            
            tk.Label(
                frame,
                text=valor,
                font=("Segoe UI", 10),
                bg="white",
                anchor="w"
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Notas
        if self.cita.get('notas'):
            tk.Label(
                contenido,
                text="📝 Notas:",
                font=("Segoe UI", 10, "bold"),
                bg="white",
                anchor="w"
            ).pack(fill=tk.X, pady=(15, 5))
            
            text = tk.Text(contenido, height=5, wrap=tk.WORD, bg="#f8f9fa")
            text.insert(1.0, self.cita['notas'])
            text.config(state=tk.DISABLED)
            text.pack(fill=tk.X, pady=5)
        
        # Botón cerrar
        tk.Button(
            self.window,
            text="Cerrar",
            font=("Segoe UI", 10),
            bg="#95a5a6",
            fg="white",
            command=self.window.destroy,
            cursor="hand2",
            width=20
        ).pack(pady=20)


class EstadisticasWindow:
    """Ventana de estadísticas."""
    
    def __init__(self, parent):
        """Inicializa la ventana."""
        self.window = tk.Toplevel(parent)
        self.window.title("📊 Estadísticas")
        self.window.geometry("600x500")
        self.window.resizable(False, False)
        
        self._crear_interfaz()
        self._cargar_estadisticas()
    
    def _crear_interfaz(self):
        """Crea la interfaz."""
        # Header
        header = tk.Frame(self.window, bg="#2c3e50", height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="📊 Estadísticas del Sistema",
            font=("Segoe UI", 14, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(pady=15)
        
        # Contenido
        self.contenido = tk.Frame(self.window, bg="white")
        self.contenido.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    def _cargar_estadisticas(self):
        """Carga las estadísticas."""
        try:
            from modules.data_manager import get_data_manager
            dm = get_data_manager()
            
            citas = dm.cargar_citas()
            pacientes = dm.cargar_pacientes()
            
            # Calcular estadísticas
            total_citas = len(citas)
            total_pacientes = len(pacientes)
            
            confirmadas = len([c for c in citas if c['estado'] == 'confirmada'])
            pendientes = len([c for c in citas if c['estado'] == 'pendiente'])
            completadas = len([c for c in citas if c['estado'] == 'completada'])
            canceladas = len([c for c in citas if c['estado'] == 'cancelada'])
            
            # Mostrar
            stats = [
                ("👥 Total Pacientes:", total_pacientes, "#3498db"),
                ("📅 Total Citas:", total_citas, "#9b59b6"),
                ("✅ Confirmadas:", confirmadas, "#27ae60"),
                ("⏳ Pendientes:", pendientes, "#f39c12"),
                ("✔️ Completadas:", completadas, "#1abc9c"),
                ("❌ Canceladas:", canceladas, "#e74c3c"),
            ]
            
            for label, valor, color in stats:
                frame = tk.Frame(self.contenido, bg="white", height=60)
                frame.pack(fill=tk.X, pady=10)
                frame.pack_propagate(False)
                
                tk.Label(
                    frame,
                    text=label,
                    font=("Segoe UI", 12, "bold"),
                    bg="white",
                    anchor="w"
                ).pack(side=tk.LEFT, padx=10)
                
                tk.Label(
                    frame,
                    text=str(valor),
                    font=("Segoe UI", 20, "bold"),
                    bg="white",
                    fg=color,
                    anchor="e"
                ).pack(side=tk.RIGHT, padx=10)
            
        except Exception as e:
            logger.error(f"Error al cargar estadísticas: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    panel = PanelCitasWindow(root)
    root.mainloop()
