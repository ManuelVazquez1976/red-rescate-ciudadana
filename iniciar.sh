#!/bin/bash
echo "========================================"
echo "   RED DE RESCATE - SISTEMA PRINCIPAL"
echo "========================================"
echo ""
echo "Instalando dependencias..."
pip3 install -r requirements.txt
echo ""
echo "Creando estructura de directorios..."
mkdir -p static logs backups reportes
echo ""
echo "Iniciando sistema..."
python3 main.py