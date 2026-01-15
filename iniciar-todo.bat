@echo off
echo ========================================
echo    RED DE RESCATE - SISTEMA COMPLETO
echo ========================================
echo.
echo Iniciando sistema principal...
start cmd /k "python main.py --demo"
timeout /t 5
echo.
echo Iniciando app ciudadana...
start cmd /k "python app-ciudadana.py"
echo.
echo URLs disponibles:
echo Sistema principal: http://localhost:8000
echo App ciudadana:     http://localhost:9000
echo.
echo Presiona cualquier tecla para salir...
pause > nul