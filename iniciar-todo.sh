#!/bin/bash
echo "========================================"
echo "   RED DE RESCATE - SISTEMA COMPLETO"
echo "========================================"
echo ""
echo "Iniciando sistema principal..."
python main.py --demo &
sleep 5
echo ""
echo "Iniciando app ciudadana..."
python app-ciudadana.py &
echo ""
echo "URLs disponibles:"
echo "Sistema principal: http://localhost:8000"
echo "App ciudadana:     http://localhost:9000"
echo ""
echo "Presiona Ctrl+C para detener todo"
wait