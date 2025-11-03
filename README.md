# 🦷 Sistema de Gestión de Citas Dentales con Chat de Voz IA

Sistema completo de gestión de citas dentales con un asistente virtual basado en inteligencia artificial que soporta interacción por voz. Incluye validaciones avanzadas, detección de intenciones y extracción de información usando GPT-4.

## 🚀 Características Principales

### Backend (FastAPI + Python)
- ✅ **API REST completa** con documentación automática (Swagger/OpenAPI)
- ✅ **Autenticación JWT** con OAuth2
- ✅ **Modelos de datos completos**: Pacientes, Dentistas, Citas
- ✅ **Validaciones avanzadas**:
  - Horarios de atención (Lun-Vie 8am-6pm, Sáb 9am-1pm)
  - Prevención de citas duplicadas
  - Verificación de disponibilidad
  - Validación de conflictos
- ✅ **IA con GPT-4**:
  - Detección de intención (agendar, cancelar, consultar)
  - Extracción de información (fecha, hora, motivo)
  - Respuestas naturales en español
- ✅ **Chat de voz**:
  - Speech-to-Text (OpenAI Whisper)
  - Text-to-Speech (gTTS)
- ✅ **Logging completo** con rotación de archivos
- ✅ **Manejo robusto de errores**

### Frontend (React + TypeScript)
- ✅ React 18 con TypeScript
- ✅ Vite para desarrollo rápido
- ✅ Zustand para manejo de estado
- ✅ React Query para cache de datos
- ✅ Componente de chat de voz interactivo
- ✅ Interfaz responsive

### Containerización
- ✅ Docker y Docker Compose
- ✅ PostgreSQL como base de datos
- ✅ Nginx para el frontend
- ✅ Volumes persistentes

## 📋 Requisitos Previos

- Docker y Docker Compose
- Node.js 18+ (para desarrollo local)
- Python 3.11+ (para desarrollo local)
- Cuenta de OpenAI con API key

## 🛠️ Instalación

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd ChatDeVozIPC2
```

### 2. Configurar variables de entorno

Copiar el archivo de ejemplo y configurar las variables:

```bash
copy .env.example .env
```

Editar `.env` y configurar:
- `SECRET_KEY`: Generar una clave secreta segura
- `OPENAI_API_KEY`: Tu API key de OpenAI
- `POSTGRES_PASSWORD`: Contraseña segura para la base de datos

### 3. Iniciar con Docker Compose

```bash
docker-compose up -d
```

Esto iniciará:
- PostgreSQL en el puerto 5432
- Backend (FastAPI) en http://localhost:8000
- Frontend (React) en http://localhost:3000

### 4. Verificar la instalación

- Backend API: http://localhost:8000/docs (Swagger UI)
- Frontend: http://localhost:3000
- Health check: http://localhost:8000/health

## 🔧 Desarrollo Local

### Backend

```bash
cd backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar servidor de desarrollo
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
npm run dev
```

## 📚 Estructura del Proyecto

```
ChatDeVozIPC2/
├── backend/
│   ├── app/
│   │   ├── core/           # Configuración, seguridad, BD
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── routes/         # Endpoints de la API
│   │   └── services/       # Servicios de IA y voz
│   ├── main.py             # Aplicación FastAPI
│   ├── requirements.txt    # Dependencias Python
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/     # Componentes React
│   │   ├── pages/          # Páginas principales
│   │   ├── services/       # Servicios API
│   │   ├── stores/         # Estado global (Zustand)
│   │   └── types/          # Tipos TypeScript
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔐 Autenticación

El sistema usa JWT tokens para autenticación:

1. **Registro**: POST `/api/v1/auth/register`
2. **Login**: POST `/api/v1/auth/login`
3. **Perfil**: GET `/api/v1/auth/me` (requiere token)

## 🗣️ Funcionalidades de Voz

### Chat de Texto
- Envía mensajes de texto al asistente
- Recibe respuestas en texto y audio

### Chat de Voz
- Graba mensajes de voz
- Conversión automática a texto (Whisper)
- Procesamiento con IA (GPT-3.5)
- Respuesta en audio (gTTS)

## 📅 Gestión de Citas

### Endpoints principales

- `GET /api/v1/appointments/` - Listar citas
- `POST /api/v1/appointments/` - Crear cita
- `GET /api/v1/appointments/{id}` - Obtener cita
- `PUT /api/v1/appointments/{id}` - Actualizar cita
- `DELETE /api/v1/appointments/{id}` - Eliminar cita

## 🗄️ Base de Datos

### Modelos principales:

- **User**: Usuarios del sistema (pacientes y dentistas)
- **Patient**: Información de pacientes
- **Dentist**: Información de dentistas
- **Appointment**: Citas programadas

## 🔄 API Endpoints

Ver documentación completa en: http://localhost:8000/docs

### Autenticación
- POST `/api/v1/auth/register` - Registro de usuario
- POST `/api/v1/auth/login` - Iniciar sesión
- GET `/api/v1/auth/me` - Perfil actual

### Citas
- GET/POST `/api/v1/appointments/` - Listar/Crear citas
- GET/PUT/DELETE `/api/v1/appointments/{id}` - Operaciones específicas

### Chat de Voz
- POST `/api/v1/voice/text` - Enviar mensaje de texto
- POST `/api/v1/voice/speech` - Enviar mensaje de voz
- GET `/api/v1/voice/audio/{filename}` - Obtener audio

## 🚢 Despliegue en Producción

### Consideraciones importantes:

1. **Seguridad**:
   - Cambiar `SECRET_KEY` por una clave segura
   - Usar HTTPS en producción
   - Configurar CORS apropiadamente

2. **Base de datos**:
   - Usar PostgreSQL en servidor dedicado
   - Configurar backups automáticos

3. **Variables de entorno**:
   - Nunca commitear `.env` con secretos
   - Usar servicios de gestión de secretos

4. **Escalabilidad**:
   - Considerar balanceador de carga
   - Usar CDN para assets estáticos
   - Implementar caché (Redis)

## 🧪 Testing

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para preguntas o soporte, contacta a través de los issues del repositorio.

## 🙏 Agradecimientos

- OpenAI por Whisper y GPT-3.5
- FastAPI y React communities
- Todos los contribuidores del proyecto
