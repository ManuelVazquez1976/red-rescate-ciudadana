# database.py - Gestión de base de datos
import sqlite3
import json
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, db_path='datos_rescate.db'):
        self.db_path = Path(db_path)
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de avistajes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS avistajes (
            id TEXT PRIMARY KEY,
            tipo TEXT,
            fecha_avistaje TEXT,
            fecha_reporte TEXT,
            cantidad INTEGER,
            ubicacion_tipo TEXT,
            coordenadas_lat REAL,
            coordenadas_lon REAL,
            paraje TEXT,
            arroyo TEXT,
            kilometro TEXT,
            lugar_nombre TEXT,
            comportamiento TEXT,
            condiciones TEXT,
            observaciones TEXT,
            nombre_reportante TEXT,
            telefono TEXT,
            email TEXT,
            sincronizado BOOLEAN DEFAULT 0,
            fecha_sincronizacion TEXT
        )
        ''')
        
        # Tabla de emergencias
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS emergencias (
            id TEXT PRIMARY KEY,
            tipo_emergencia TEXT,
            descripcion TEXT,
            fecha_reporte TEXT,
            cantidad_animales INTEGER,
            estado_animal TEXT,
            ubicacion_tipo TEXT,
            coordenadas_lat REAL,
            coordenadas_lon REAL,
            paraje TEXT,
            arroyo TEXT,
            kilometro TEXT,
            lugar_nombre TEXT,
            nombre_reportante TEXT,
            telefono TEXT,
            sincronizado BOOLEAN DEFAULT 0,
            fecha_sincronizacion TEXT,
            atendida BOOLEAN DEFAULT 0,
            atendida_por TEXT,
            fecha_atencion TEXT
        )
        ''')
        
        # Tabla de rescates
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS rescates (
            id TEXT PRIMARY KEY,
            id_emergencia TEXT,
            fecha_rescate TEXT,
            equipo_rescate TEXT,
            veterinario TEXT,
            estado_animal_rescate TEXT,
            traslado_a TEXT,
            observaciones TEXT,
            FOREIGN KEY (id_emergencia) REFERENCES emergencias (id)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def guardar_avistaje(self, avistaje):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO avistajes VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        ''', (
            avistaje.get('id'),
            avistaje.get('tipo'),
            avistaje.get('fecha_avistaje'),
            avistaje.get('fecha_reporte'),
            avistaje.get('cantidad', 1),
            avistaje.get('ubicacion_tipo'),
            avistaje.get('coordenadas_lat'),
            avistaje.get('coordenadas_lon'),
            avistaje.get('paraje'),
            avistaje.get('arroyo'),
            avistaje.get('kilometro'),
            avistaje.get('lugar_nombre'),
            avistaje.get('comportamiento'),
            avistaje.get('condiciones'),
            avistaje.get('observaciones'),
            avistaje.get('nombre_reportante'),
            avistaje.get('telefono'),
            avistaje.get('email'),
            0,  # sincronizado
            None  # fecha_sincronizacion
        ))
        
        conn.commit()
        conn.close()
    
    def guardar_emergencia(self, emergencia):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO emergencias VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        ''', (
            emergencia.get('id'),
            emergencia.get('tipo_emergencia'),
            emergencia.get('descripcion'),
            emergencia.get('fecha_reporte'),
            emergencia.get('cantidad_animales', 1),
            emergencia.get('estado_animal'),
            emergencia.get('ubicacion_tipo'),
            emergencia.get('coordenadas_lat'),
            emergencia.get('coordenadas_lon'),
            emergencia.get('paraje'),
            emergencia.get('arroyo'),
            emergencia.get('kilometro'),
            emergencia.get('lugar_nombre'),
            emergencia.get('nombre_reportante'),
            emergencia.get('telefono'),
            0,  # sincronizado
            None,  # fecha_sincronizacion
            0,  # atendida
            None  # fecha_atencion
        ))
        
        conn.commit()
        conn.close()
    
    def obtener_datos_pendientes(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Avistajes pendientes
        cursor.execute('SELECT * FROM avistajes WHERE sincronizado = 0')
        avistajes = cursor.fetchall()
        
        # Emergencias pendientes
        cursor.execute('SELECT * FROM emergencias WHERE sincronizado = 0')
        emergencias = cursor.fetchall()
        
        conn.close()
        
        return {
            'avistajes': avistajes,
            'emergencias': emergencias
        }

# Instancia global
db = Database()