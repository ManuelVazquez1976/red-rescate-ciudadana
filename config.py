# config.py - Configuración de la Red de Rescate
import os
from pathlib import Path

# Directorio base
BASE_DIR = Path(__file__).parent

# Configuración de base de datos
DATABASE_CONFIG = {
    'provider': 'sqlite',
    'filename': str(BASE_DIR / 'datos_rescate.db'),
    'create_db': True
}

# Configuración de red
NETWORK_CONFIG = {
    'app_ciudadana_port': 9000,
    'sistema_principal_port': 8000,
    'allowed_hosts': ['*']
}

# Configuración de especie
ESPECIE_CONFIG = {
    'nombre_cientifico': 'Blastocerus dichotomus',
    'nombre_comun': 'Ciervo de los Pantanos',
    'estado_conservacion': 'Vulnerable',
    'region': 'Delta del Paraná'
}

# Contactos de emergencia
CONTACTOS_EMERGENCIA = {
    'guardaparques': '0221-4815099',
    'denuncias_ambientales': '0800-222-2345',
    'rescate_fauna': '011-1234-5678'
}

# Configuración de sincronización
SYNC_CONFIG = {
    'intervalo_sincronizacion': 300,  # segundos
    'max_intentos': 3,
    'timeout': 30
}