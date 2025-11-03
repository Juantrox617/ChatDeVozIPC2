/**
 * SISTEMA DE CITAS DENTAL CON VOZ E IA
 * JavaScript para manejo de reconocimiento de voz y comunicación con backend
 * 
 * TECNOLOGÍAS USADAS:
 * - Web Speech API (reconocimiento de voz del navegador)
 * - Fetch API (comunicación con backend)
 * - OpenAI TTS (síntesis de voz desde backend)
 */

// Variables globales
let recognition;
let isRecording = false;
let autoSpeak = true;
let currentAudio = null;

// Elementos del DOM
const micButton = document.getElementById('micButton');
const chatMessages = document.getElementById('chatMessages');
const transcriptPreview = document.getElementById('transcriptPreview');
const statusText = document.getElementById('statusText');
const autoSpeakToggle = document.getElementById('autoSpeak');
const refreshButton = document.getElementById('refreshButton');
const appointmentsList = document.getElementById('appointmentsList');

// Inicializar Web Speech API
function initSpeechRecognition() {
    console.log('🎤 Inicializando reconocimiento de voz...');
    
    // Verificar compatibilidad del navegador
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        console.error('❌ Navegador no soporta Web Speech API');
        alert('Tu navegador no soporta reconocimiento de voz. Usa Chrome, Edge o Safari.');
        updateStatus('Navegador no compatible', 'error');
        return false;
    }

    // Crear instancia de reconocimiento de voz
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    try {
        recognition = new SpeechRecognition();
        console.log('✅ Instancia de reconocimiento creada');
    } catch (error) {
        console.error('❌ Error al crear reconocimiento:', error);
        alert('Error al inicializar reconocimiento de voz');
        return false;
    }
    
    // Configuración del reconocimiento
    recognition.lang = 'es-ES';  // Español
    recognition.continuous = false;  // No continuo (por presión de botón)
    recognition.interimResults = true;  // Mostrar resultados intermedios
    recognition.maxAlternatives = 1;

    // Evento: Resultado del reconocimiento
    recognition.onresult = (event) => {
        const transcript = Array.from(event.results)
            .map(result => result[0].transcript)
            .join('');

        transcriptPreview.textContent = transcript;

        // Si es resultado final, enviar al servidor
        if (event.results[0].isFinal) {
            console.log('Transcripción final:', transcript);
            enviarMensaje(transcript);
        }
    };

    // Evento: Error en reconocimiento
    recognition.onerror = (event) => {
        console.error('Error en reconocimiento:', event.error);
        let errorMsg = 'Error al reconocer voz';
        
        switch(event.error) {
            case 'no-speech':
                errorMsg = 'No se detectó voz. Intenta de nuevo.';
                break;
            case 'audio-capture':
                errorMsg = 'No se detectó micrófono. Verifica tu dispositivo.';
                break;
            case 'not-allowed':
                errorMsg = 'Permiso de micrófono denegado.';
                break;
        }
        
        updateStatus(errorMsg, 'error');
        stopRecording();
    };

    // Evento: Fin de reconocimiento
    recognition.onend = () => {
        stopRecording();
    };

    // Evento: Inicio de reconocimiento
    recognition.onstart = () => {
        console.log('✅ Reconocimiento iniciado');
        updateStatus('🎤 Escuchando...', 'listening');
    };
    
    console.log('✅ Reconocimiento de voz configurado correctamente');
    return true;
}

// Iniciar grabación
function startRecording() {
    console.log('🎤 Intentando iniciar grabación...');
    
    if (!recognition) {
        console.error('❌ Reconocimiento no inicializado');
        alert('Reconocimiento de voz no disponible. Recarga la página.');
        return;
    }

    if (isRecording) {
        console.log('⚠️ Ya está grabando');
        return;
    }

    isRecording = true;
    micButton.classList.add('recording');
    transcriptPreview.textContent = 'Escuchando...';
    
    try {
        recognition.start();
        console.log('✅ recognition.start() llamado');
    } catch (error) {
        console.error('❌ Error al iniciar:', error);
        updateStatus('Error al iniciar micrófono', 'error');
        stopRecording();
    }
}

// Detener grabación
function stopRecording() {
    console.log('🛑 Deteniendo grabación...');
    isRecording = false;
    micButton.classList.remove('recording');
    transcriptPreview.textContent = 'Presiona y mantén el micrófono para hablar...';
    updateStatus('Listo para ayudarte', 'ready');
}

// Enviar mensaje al backend
async function enviarMensaje(mensaje) {
    if (!mensaje.trim()) return;

    // Mostrar mensaje del usuario
    addMessage(mensaje, 'user');
    updateStatus('🤖 Procesando...', 'processing');

    try {
        // Llamada al backend
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ mensaje: mensaje })
        });

        const data = await response.json();

        if (data.success) {
            // Mostrar respuesta del bot
            addMessage(data.respuesta, 'bot');
            
            // Reproducir respuesta de voz si está activado
            if (autoSpeak) {
                await reproducirVoz(data.respuesta);
            }

            // Actualizar lista de citas
            cargarCitas();
            
            updateStatus('Listo para ayudarte', 'ready');
        } else {
            addMessage('Lo siento, ocurrió un error. Intenta de nuevo.', 'bot');
            updateStatus('Error al procesar', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        addMessage('Error de conexión. Verifica que el servidor esté activo.', 'bot');
        updateStatus('Error de conexión', 'error');
    }
}

// Reproducir voz usando OpenAI TTS
async function reproducirVoz(texto) {
    try {
        // Detener audio anterior si existe
        if (currentAudio) {
            currentAudio.pause();
            currentAudio = null;
        }

        updateStatus('🔊 Reproduciendo...', 'speaking');

        // Obtener audio del backend
        const response = await fetch('/api/tts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ texto: texto })
        });

        if (response.ok) {
            const audioBlob = await response.blob();
            const audioUrl = URL.createObjectURL(audioBlob);
            
            currentAudio = new Audio(audioUrl);
            currentAudio.onended = () => {
                updateStatus('Listo para ayudarte', 'ready');
                URL.revokeObjectURL(audioUrl);
            };
            
            await currentAudio.play();
        }
    } catch (error) {
        console.error('Error al reproducir voz:', error);
        updateStatus('Listo para ayudarte', 'ready');
    }
}

// Agregar mensaje al chat
function addMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = sender === 'user' ? '👤' : '🤖';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    // Convertir saltos de línea a párrafos
    const paragraphs = text.split('\n').filter(p => p.trim());
    paragraphs.forEach(p => {
        const paragraph = document.createElement('p');
        paragraph.textContent = p;
        content.appendChild(paragraph);
    });
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    chatMessages.appendChild(messageDiv);
    
    // Scroll automático al último mensaje
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Actualizar estado
function updateStatus(text, type) {
    statusText.textContent = text;
    const statusDot = document.querySelector('.status-dot');
    
    // Cambiar color del indicador según el estado
    const colors = {
        'ready': '#10b981',
        'listening': '#f59e0b',
        'processing': '#3b82f6',
        'speaking': '#8b5cf6',
        'error': '#ef4444'
    };
    
    statusDot.style.background = colors[type] || colors.ready;
}

// Cargar citas desde el backend
async function cargarCitas() {
    try {
        const response = await fetch('/api/citas');
        const citas = await response.json();
        
        appointmentsList.innerHTML = '';
        
        if (citas.length === 0) {
            appointmentsList.innerHTML = '<p class="no-appointments">No hay citas agendadas aún</p>';
            return;
        }

        // Ordenar citas por fecha y hora
        citas.sort((a, b) => {
            const dateA = new Date(`${a.fecha} ${a.hora}`);
            const dateB = new Date(`${b.fecha} ${b.hora}`);
            return dateA - dateB;
        });

        // Crear tarjetas de citas
        citas.forEach(cita => {
            const card = crearTarjetaCita(cita);
            appointmentsList.appendChild(card);
        });
    } catch (error) {
        console.error('Error al cargar citas:', error);
        appointmentsList.innerHTML = '<p class="no-appointments">Error al cargar citas</p>';
    }
}

// Crear tarjeta de cita
function crearTarjetaCita(cita) {
    const card = document.createElement('div');
    card.className = 'appointment-card';
    
    card.innerHTML = `
        <div class="appointment-header">
            <div class="appointment-name">${cita.nombre}</div>
            <div class="appointment-type">${cita.tipo}</div>
        </div>
        <div class="appointment-details">
            <div class="appointment-detail">
                📅 ${formatearFecha(cita.fecha)}
            </div>
            <div class="appointment-detail">
                🕐 ${cita.hora}
            </div>
        </div>
        <div class="appointment-details">
            <div class="appointment-detail">
                📞 ${cita.telefono || 'No proporcionado'}
            </div>
        </div>
        <button class="btn-delete" onclick="eliminarCita(${cita.id})">
            🗑️ Cancelar cita
        </button>
    `;
    
    return card;
}

// Formatear fecha
function formatearFecha(fecha) {
    const opciones = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    return new Date(fecha + 'T00:00:00').toLocaleDateString('es-ES', opciones);
}

// Eliminar cita
async function eliminarCita(citaId) {
    if (!confirm('¿Estás seguro de cancelar esta cita?')) {
        return;
    }

    try {
        const response = await fetch(`/api/citas/${citaId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            addMessage('Cita cancelada exitosamente.', 'bot');
            cargarCitas();
        } else {
            alert('Error al cancelar la cita');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error de conexión');
    }
}

// Event Listeners
micButton.addEventListener('mousedown', startRecording);
micButton.addEventListener('mouseup', () => {
    if (isRecording) {
        recognition.stop();
    }
});

// También para touch en móviles
micButton.addEventListener('touchstart', (e) => {
    e.preventDefault();
    startRecording();
});

micButton.addEventListener('touchend', (e) => {
    e.preventDefault();
    if (isRecording) {
        recognition.stop();
    }
});

autoSpeakToggle.addEventListener('change', (e) => {
    autoSpeak = e.target.checked;
});

refreshButton.addEventListener('click', cargarCitas);

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    console.log('═══════════════════════════════════════');
    console.log('🦷 Sistema de Citas Dental iniciado');
    console.log('IA: OpenAI GPT-4 + TTS');
    console.log('Voz: Web Speech API');
    console.log('═══════════════════════════════════════');
    
    // Verificar elementos del DOM
    console.log('Verificando elementos del DOM...');
    console.log('- micButton:', micButton ? '✅' : '❌');
    console.log('- chatMessages:', chatMessages ? '✅' : '❌');
    console.log('- transcriptPreview:', transcriptPreview ? '✅' : '❌');
    
    const speechInitialized = initSpeechRecognition();
    if (speechInitialized) {
        console.log('✅ Todo inicializado correctamente');
    } else {
        console.error('❌ Error en inicialización');
    }
    
    cargarCitas();
    updateStatus('Listo para ayudarte', 'ready');
    
    console.log('═══════════════════════════════════════');
    console.log('💡 INSTRUCCIONES:');
    console.log('1. Presiona y MANTÉN el botón del micrófono');
    console.log('2. Habla claramente');
    console.log('3. Suelta el botón');
    console.log('═══════════════════════════════════════');
});

// Prevenir que el botón pierda el foco al presionar
micButton.addEventListener('mouseout', (e) => {
    if (isRecording && e.buttons === 1) {
        // Seguir grabando incluso si el cursor sale del botón
        e.preventDefault();
    }
});

// Manejo de errores globales
window.addEventListener('error', (e) => {
    console.error('Error global:', e.error);
});
