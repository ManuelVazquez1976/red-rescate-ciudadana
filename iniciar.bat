@echo off
echo ========================================
echo    RED DE RESCATE - SISTEMA PRINCIPAL
echo ========================================
echo.
echo Instalando dependencias...
pip install -r requirements.txt
echo.
echo Creando estructura de directorios...
if not exist static mkdir static
if not exist logs mkdir logs
if not exist backups mkdir backups
if not exist reportes mkdir reportes
echo.
echo Iniciando sistema...
python main.py
pause