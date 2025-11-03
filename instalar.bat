@echo off
REM Script de instalación para Sistema de Citas Dental con IA

echo ================================================================
echo  INSTALACION DE SISTEMA DE CITAS DENTAL CON VOZ E IA
echo  Proyecto IPC2 - USAC
echo ================================================================
echo.

echo [1/4] Verificando Python...
python --version
if errorlevel 1 (
    echo ERROR: Python no esta instalado
    echo Por favor instala Python 3.8 o superior desde: https://www.python.org/
    pause
    exit /b 1
)
echo.

echo [2/4] Instalando dependencias...
pip install Flask==3.0.0
pip install openai==1.3.0
pip install python-dotenv==1.0.0
echo.

echo [3/4] Verificando instalacion...
pip list | findstr Flask
pip list | findstr openai
pip list | findstr python-dotenv
echo.

echo [4/4] Sistema listo!
echo.
echo ================================================================
echo  INSTALACION COMPLETADA EXITOSAMENTE
echo ================================================================
echo.
echo Para iniciar el sistema, ejecuta:
echo    python app.py
echo.
echo Luego abre tu navegador en: http://localhost:5000
echo ================================================================
pause
