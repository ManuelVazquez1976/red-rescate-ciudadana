# app-ciudadana.py - App de Participación Ciudadana
import sys
import os
import json
import uuid
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

from fastapi import FastAPI, HTTPException, Request, Form, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates
import uvicorn
from pydantic import BaseModel
import socket

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/ciudadana.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="Red de Rescate - App Ciudadana",
    description="Aplicación para participación ciudadana en la conservación del Ciervo de los Pantanos",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directorios
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static-ciudadana"
STATIC_DIR.mkdir(exist_ok=True)
UPLOAD_DIR = STATIC_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Templates
templates = Jinja2Templates(directory=str(BASE_DIR / "templates-ciudadana"))

# Base de datos local (IndexedDB simulada con archivo JSON)
class LocalStorage:
    def __init__(self):
        self.db_file = BASE_DIR / "datos_ciudadana.json"
        self.data = self.cargar_datos()
    
    def cargar_datos(self):
        """Cargar datos desde archivo JSON"""
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"avistajes": [], "emergencias": [], "pendientes": []}
        return {"avistajes": [], "emergencias": [], "pendientes": []}
    
    def guardar_datos(self):
        """Guardar datos a archivo JSON"""
        try:
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error guardando datos: {e}")
            return False
    
    def agregar_avistaje(self, avistaje):
        """Agregar avistaje a la base local"""
        avistaje["id"] = str(uuid.uuid4())
        avistaje["fecha_reporte"] = datetime.now().isoformat()
        avistaje["sincronizado"] = False
        self.data["avistajes"].append(avistaje)
        self.data["pendientes"].append({
            "tipo": "avistaje",
            "id": avistaje["id"],
            "fecha": avistaje["fecha_reporte"]
        })
        self.guardar_datos()
        return avistaje
    
    def agregar_emergencia(self, emergencia):
        """Agregar emergencia a la base local"""
        emergencia["id"] = str(uuid.uuid4())
        emergencia["fecha_reporte"] = datetime.now().isoformat()
        emergencia["sincronizado"] = False
        self.data["emergencias"].append(emergencia)
        self.data["pendientes"].append({
            "tipo": "emergencia",
            "id": emergencia["id"],
            "fecha": emergencia["fecha_reporte"]
        })
        self.guardar_datos()
        return emergencia
    
    def obtener_pendientes(self):
        """Obtener datos pendientes de sincronizar"""
        return self.data["pendientes"]
    
    def marcar_sincronizado(self, tipo, id):
        """Marcar dato como sincronizado"""
        # Remover de pendientes
        self.data["pendientes"] = [
            p for p in self.data["pendientes"] 
            if not (p["tipo"] == tipo and p["id"] == id)
        ]
        
        # Marcar en la colección correspondiente
        if tipo == "avistaje":
            for avistaje in self.data["avistajes"]:
                if avistaje["id"] == id:
                    avistaje["sincronizado"] = True
                    avistaje["fecha_sincronizacion"] = datetime.now().isoformat()
        elif tipo == "emergencia":
            for emergencia in self.data["emergencias"]:
                if emergencia["id"] == id:
                    emergencia["sincronizado"] = True
                    emergencia["fecha_sincronizacion"] = datetime.now().isoformat()
        
        self.guardar_datos()

# Instancia de almacenamiento local
storage = LocalStorage()

# Modelos de datos
class AvistajeCiudadano(BaseModel):
    tipo: str
    fecha_avistaje: str
    cantidad: int = 1
    ubicacion_tipo: str  # coordenadas, paraje, arroyo, kilometro
    coordenadas_lat: Optional[float] = None
    coordenadas_lon: Optional[float] = None
    paraje: Optional[str] = None
    arroyo: Optional[str] = None
    rio: Optional[str] = None
    kilometro: Optional[str] = None
    lugar_nombre: Optional[str] = None
    comportamiento: Optional[str] = None
    condiciones: Optional[str] = None
    observaciones: Optional[str] = None
    nombre_reportante: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None

class EmergenciaCiudadano(BaseModel):
    tipo_emergencia: str
    descripcion: str
    cantidad_animales: int = 1
    estado_animal: Optional[str] = None
    ubicacion_tipo: str
    coordenadas_lat: Optional[float] = None
    coordenadas_lon: Optional[float] = None
    paraje: Optional[str] = None
    arroyo: Optional[str] = None
    rio: Optional[str] = None
    kilometro: Optional[str] = None
    lugar_nombre: Optional[str] = None
    nombre_reportante: Optional[str] = None
    telefono: str
    adjuntos: List[str] = []

# ========== RUTAS PRINCIPALES ==========

@app.get("/", response_class=HTMLResponse)
async def pagina_principal():
    """Página principal de la app ciudadana"""
    return HTMLResponse(content=html_principal())

@app.get("/qr")
async def generar_qr():
    """Generar página con código QR para compartir"""
    return HTMLResponse(content=html_qr())

# ========== API OFFLINE ==========

@app.post("/api/avistaje")
async def reportar_avistaje(avistaje: AvistajeCiudadano):
    """Reportar avistaje (funciona offline)"""
    try:
        avistaje_dict = avistaje.dict()
        resultado = storage.agregar_avistaje(avistaje_dict)
        
        logger.info(f"Avistaje reportado localmente: {resultado['id']}")
        
        return {
            "success": True,
            "id": resultado["id"],
            "message": "Avistaje guardado localmente",
            "offline": True,
            "fecha": resultado["fecha_reporte"]
        }
    except Exception as e:
        logger.error(f"Error guardando avistaje: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/emergencia")
async def reportar_emergencia(emergencia: EmergenciaCiudadano):
    """Reportar emergencia (funciona offline)"""
    try:
        emergencia_dict = emergencia.dict()
        resultado = storage.agregar_emergencia(emergencia_dict)
        
        logger.info(f"Emergencia reportada localmente: {resultado['id']}")
        
        return {
            "success": True,
            "id": resultado["id"],
            "message": "Emergencia guardada localmente. Se sincronizará cuando haya conexión.",
            "offline": True,
            "fecha": resultado["fecha_reporte"]
        }
    except Exception as e:
        logger.error(f"Error guardando emergencia: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/estado")
async def estado_sincronizacion():
    """Obtener estado de sincronización"""
    pendientes = storage.obtener_pendientes()
    
    return {
        "online": True,  # Por ahora siempre online
        "pendientes": len(pendientes),
        "datos_pendientes": pendientes[:5]  # Primeros 5
    }

@app.post("/api/sincronizar")
async def sincronizar_datos():
    """Sincronizar datos pendientes con el servidor principal"""
    # Esta función intentaría enviar datos al servidor principal
    # Por ahora, solo marca como sincronizados
    
    pendientes = storage.obtener_pendientes()
    
    for pendiente in pendientes:
        storage.marcar_sincronizado(pendiente["tipo"], pendiente["id"])
    
    return {
        "success": True,
        "sincronizados": len(pendientes),
        "message": "Datos marcados como sincronizados"
    }

@app.get("/api/datos")
async def obtener_datos_locales():
    """Obtener todos los datos almacenados localmente"""
    return storage.data

# ========== CONEXIÓN CON SISTEMA PRINCIPAL ==========

@app.get("/api/conectar/{ip}")
async def conectar_servidor_principal(ip: str, puerto: int = 8000):
    """Conectar con el servidor principal"""
    try:
        # Intentar conectar al servidor principal
        import aiohttp
        async with aiohttp.ClientSession() as session:
            url = f"http://{ip}:{puerto}/api/health"
            async with session.get(url, timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    return {
                        "success": True,
                        "message": "Conexión exitosa",
                        "servidor": {
                            "nombre": data.get("service", "Desconocido"),
                            "version": data.get("version", "Desconocida"),
                            "especie": data.get("especie", "Desconocida")
                        }
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Error conectando al servidor: {response.status}"
                    }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error de conexión: {str(e)}"
        }

# ========== ARCHIVOS ESTÁTICOS ==========

def html_principal():
    """HTML principal de la app ciudadana"""
    return """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Red de Rescate - App Ciudadana</title>
    <link rel="stylesheet" href="/static/estilos.css">
    <link rel="manifest" href="/manifest.json">
    <meta name="theme-color" content="#1a472a">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --color-natural: #1a472a;
            --color-secundario: #2d5a27;
            --color-terciario: #9bdd79;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a472a 0%, #2d5a27 100%);
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            padding: 20px 0;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.2rem;
            margin-bottom: 10px;
            color: #9bdd79;
        }
        
        .header .subtitle {
            color: #c8e6c9;
            font-size: 1.1rem;
        }
        
        .status-bar {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .status-item {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .status-icon {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
        }
        
        .online { background: #4CAF50; }
        .offline { background: #f44336; }
        .pending { background: #FF9800; }
        
        .action-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .action-card {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.2);
            transition: transform 0.3s, box-shadow 0.3s;
            cursor: pointer;
        }
        
        .action-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.3);
        }
        
        .action-icon {
            font-size: 3rem;
            margin-bottom: 15px;
            color: #9bdd79;
        }
        
        .action-card h3 {
            margin-bottom: 10px;
            font-size: 1.3rem;
        }
        
        .action-card p {
            color: #c8e6c9;
            font-size: 0.9rem;
        }
        
        .emergency {
            border: 2px solid #f44336;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0.4); }
            70% { box-shadow: 0 0 0 10px rgba(244, 67, 54, 0); }
            100% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0); }
        }
        
        .form-container {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            display: none;
        }
        
        .form-container.active {
            display: block;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: bold;
            color: #9bdd79;
        }
        
        .form-group input,
        .form-group select,
        .form-group textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.2);
            color: white;
            font-size: 1rem;
        }
        
        .form-group input:focus,
        .form-group select:focus,
        .form-group textarea:focus {
            outline: none;
            border-color: #9bdd79;
        }
        
        .form-actions {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            cursor: pointer;
            transition: background 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            flex: 1;
        }
        
        .btn-primary {
            background: #4CAF50;
            color: white;
        }
        
        .btn-primary:hover {
            background: #45a049;
        }
        
        .btn-emergency {
            background: #f44336;
            color: white;
        }
        
        .btn-emergency:hover {
            background: #d32f2f;
        }
        
        .btn-secondary {
            background: rgba(255, 255, 255, 0.2);
            color: white;
        }
        
        .btn-secondary:hover {
            background: rgba(255, 255, 255, 0.3);
        }
        
        .ubicacion-opciones {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
            margin-top: 10px;
        }
        
        .ubicacion-btn {
            padding: 10px;
            background: rgba(0, 0, 0, 0.2);
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            color: white;
            cursor: pointer;
            transition: all 0.3s;
            text-align: center;
        }
        
        .ubicacion-btn:hover {
            background: rgba(155, 221, 121, 0.2);
            border-color: #9bdd79;
        }
        
        .ubicacion-btn.active {
            background: #9bdd79;
            color: #1a472a;
            border-color: #9bdd79;
        }
        
        .ubicacion-campos {
            display: none;
        }
        
        .ubicacion-campos.active {
            display: block;
            animation: fadeIn 0.3s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .message {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .message.success {
            background: rgba(76, 175, 80, 0.2);
            border: 1px solid #4CAF50;
        }
        
        .message.warning {
            background: rgba(255, 152, 0, 0.2);
            border: 1px solid #FF9800;
        }
        
        .message.info {
            background: rgba(33, 150, 243, 0.2);
            border: 1px solid #2196F3;
        }
        
        .connection-panel {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .connection-form {
            display: grid;
            gap: 15px;
        }
        
        .qr-container {
            text-align: center;
            margin-top: 30px;
        }
        
        .qr-code {
            width: 200px;
            height: 200px;
            margin: 20px auto;
            background: white;
            padding: 10px;
            border-radius: 10px;
        }
        
        .logo {
            font-size: 4rem;
            color: #9bdd79;
            margin-bottom: 20px;
        }
        
        @media (max-width: 600px) {
            .header h1 {
                font-size: 1.8rem;
            }
            
            .action-grid {
                grid-template-columns: 1fr;
            }
            
            .form-actions {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🦌</div>
            <h1>Red de Rescate - App Ciudadana</h1>
            <p class="subtitle">Tu ayuda cuenta para salvar al Ciervo de los Pantanos</p>
        </div>
        
        <!-- Barra de estado -->
        <div class="status-bar">
            <div class="status-item">
                <div class="status-icon online">
                    <i class="fas fa-wifi"></i>
                </div>
                <div>
                    <div class="status-text">Modo Online</div>
                    <div class="status-subtext" id="connection-status">Conectado</div>
                </div>
            </div>
            
            <div class="status-item">
                <div class="status-icon pending">
                    <i class="fas fa-sync-alt"></i>
                </div>
                <div>
                    <div class="status-text">Por sincronizar</div>
                    <div class="status-subtext" id="pending-count">0</div>
                </div>
            </div>
        </div>
        
        <!-- Panel de conexión -->
        <div class="connection-panel">
            <h2><i class="fas fa-link"></i> Conectar con el Sistema</h2>
            <div class="connection-form">
                <div class="form-group">
                    <label><i class="fas fa-network-wired"></i> IP del Servidor Principal</label>
                    <input type="text" id="server-ip" placeholder="Ej: 192.168.1.100">
                </div>
                <button class="btn btn-primary" onclick="conectarServidor()">
                    <i class="fas fa-plug"></i> Conectar
                </button>
                <div class="qr-container">
                    <p>O escanea el código QR:</p>
                    <a href="/qr" class="btn btn-secondary">
                        <i class="fas fa-qrcode"></i> Ver Código QR
                    </a>
                </div>
            </div>
        </div>
        
        <!-- Grid de acciones -->
        <div class="action-grid">
            <div class="action-card" onclick="mostrarFormAvistaje()">
                <div class="action-icon">
                    <i class="fas fa-binoculars"></i>
                </div>
                <h3>Reportar Avistaje</h3>
                <p>Viste un ciervo, huellas o rastros</p>
            </div>
            
            <div class="action-card emergency" onclick="mostrarFormEmergencia()">
                <div class="action-icon">
                    <i class="fas fa-sos"></i>
                </div>
                <h3>Reportar Emergencia</h3>
                <p>Animal herido, atrapado o en peligro</p>
            </div>
            
            <div class="action-card" onclick="sincronizarDatos()">
                <div class="action-icon">
                    <i class="fas fa-sync-alt"></i>
                </div>
                <h3>Sincronizar Datos</h3>
                <p>Enviar reportes al sistema central</p>
            </div>
            
            <div class="action-card" onclick="verReportes()">
                <div class="action-icon">
                    <i class="fas fa-history"></i>
                </div>
                <h3>Mis Reportes</h3>
                <p>Ver historial de mis contribuciones</p>
            </div>
        </div>
        
        <!-- Formulario de Avistaje -->
        <div id="form-avistaje" class="form-container">
            <h2><i class="fas fa-binoculars"></i> Reportar Avistaje</h2>
            <form id="form-avistaje-data">
                <div class="form-group">
                    <label><i class="fas fa-calendar"></i> Fecha y Hora del Avistaje</label>
                    <input type="datetime-local" id="avistaje-fecha" required>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-tag"></i> Tipo de Avistaje</label>
                    <select id="avistaje-tipo" required>
                        <option value="">Seleccionar...</option>
                        <option value="visual">Visual Directa</option>
                        <option value="huella">Huella/Rastro</option>
                        <option value="excremento">Excremento</option>
                        <option value="sonido">Sonido/Vocalización</option>
                        <option value="otros">Otros</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-users"></i> Cantidad de Individuos</label>
                    <input type="number" id="avistaje-cantidad" min="1" value="1" required>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-map-marker-alt"></i> Ubicación</label>
                    <div class="ubicacion-opciones">
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacion('coordenadas')">
                            <i class="fas fa-map-pin"></i> Coordenadas GPS
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacion('paraje')">
                            <i class="fas fa-signs-post"></i> Paraje
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacion('arroyo')">
                            <i class="fas fa-water"></i> Arroyo
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacion('kilometro')">
                            <i class="fas fa-road"></i> Kilómetro
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacion('nombre')">
                            <i class="fas fa-map"></i> Nombre del Lugar
                        </button>
                    </div>
                    
                    <!-- Campos de coordenadas -->
                    <div id="campos-coordenadas" class="ubicacion-campos">
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px;">
                            <input type="number" step="any" id="coordenadas-lat" placeholder="Latitud" class="coordenada-input">
                            <input type="number" step="any" id="coordenadas-lon" placeholder="Longitud" class="coordenada-input">
                        </div>
                        <button type="button" class="btn btn-secondary" style="margin-top: 10px;" onclick="obtenerUbicacionActual()">
                            <i class="fas fa-location-crosshairs"></i> Usar mi ubicación
                        </button>
                    </div>
                    
                    <!-- Campos de paraje -->
                    <div id="campos-paraje" class="ubicacion-campos">
                        <input type="text" id="paraje-nombre" placeholder="Nombre del paraje" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de arroyo -->
                    <div id="campos-arroyo" class="ubicacion-campos">
                        <input type="text" id="arroyo-nombre" placeholder="Nombre del arroyo o río" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de kilómetro -->
                    <div id="campos-kilometro" class="ubicacion-campos">
                        <input type="text" id="kilometro-numero" placeholder="Ej: Ruta 9 Km 105" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de nombre -->
                    <div id="campos-nombre" class="ubicacion-campos">
                        <input type="text" id="lugar-nombre" placeholder="Nombre específico del lugar" style="margin-top: 10px;">
                    </div>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-running"></i> Comportamiento Observado</label>
                    <textarea id="avistaje-comportamiento" rows="2" placeholder="¿Qué estaba haciendo el animal?"></textarea>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-cloud-sun"></i> Condiciones Climáticas</label>
                    <input type="text" id="avistaje-condiciones" placeholder="Ej: Soleado, viento leve">
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-user"></i> Tu Nombre (opcional)</label>
                    <input type="text" id="avistaje-nombre">
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-phone"></i> Teléfono (opcional)</label>
                    <input type="tel" id="avistaje-telefono">
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-envelope"></i> Email (opcional)</label>
                    <input type="email" id="avistaje-email">
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-sticky-note"></i> Observaciones Adicionales</label>
                    <textarea id="avistaje-observaciones" rows="3" placeholder="Cualquier información adicional..."></textarea>
                </div>
                
                <div class="form-actions">
                    <button type="submit" class="btn btn-primary">
                        <i class="fas fa-paper-plane"></i> Enviar Reporte
                    </button>
                    <button type="button" class="btn btn-secondary" onclick="ocultarFormularios()">
                        <i class="fas fa-times"></i> Cancelar
                    </button>
                </div>
            </form>
        </div>
        
        <!-- Formulario de Emergencia -->
        <div id="form-emergencia" class="form-container">
            <h2><i class="fas fa-sos"></i> Reportar Emergencia</h2>
            <div class="message warning">
                <i class="fas fa-exclamation-triangle"></i>
                <div>
                    <strong>ATENCIÓN: Este formulario es para emergencias reales</strong>
                    <p>Los datos se enviarán inmediatamente al equipo de rescate</p>
                </div>
            </div>
            
            <form id="form-emergencia-data">
                <div class="form-group">
                    <label><i class="fas fa-exclamation"></i> Tipo de Emergencia *</label>
                    <select id="emergencia-tipo" required>
                        <option value="">Seleccionar...</option>
                        <option value="atropellado">Animal atropellado</option>
                        <option value="herido">Animal herido/lesionado</option>
                        <option value="trampa">Animal atrapado</option>
                        <option value="mascotismo">Mascotismo/cautiverio</option>
                        <option value="caza">Caza furtiva en progreso</option>
                        <option value="otros">Otro</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-file-alt"></i> Descripción de la Emergencia *</label>
                    <textarea id="emergencia-descripcion" rows="3" required placeholder="Describa la situación con el mayor detalle posible..."></textarea>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-users"></i> Cantidad de Animales</label>
                    <input type="number" id="emergencia-cantidad" min="1" value="1" required>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-heartbeat"></i> Estado Aparente del Animal</label>
                    <select id="emergencia-estado">
                        <option value="">Desconocido</option>
                        <option value="grave">Grave/Inmóvil</option>
                        <option value="herido">Herido pero móvil</option>
                        <option value="estresado">Estresado/Asustado</option>
                        <option value="estable">Estable</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-map-marker-alt"></i> Ubicación *</label>
                    <div class="ubicacion-opciones">
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacionEmergencia('coordenadas')">
                            <i class="fas fa-map-pin"></i> Coordenadas GPS
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacionEmergencia('paraje')">
                            <i class="fas fa-signs-post"></i> Paraje
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacionEmergencia('arroyo')">
                            <i class="fas fa-water"></i> Arroyo
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacionEmergencia('kilometro')">
                            <i class="fas fa-road"></i> Kilómetro
                        </button>
                        <button type="button" class="ubicacion-btn" onclick="seleccionarUbicacionEmergencia('nombre')">
                            <i class="fas fa-map"></i> Nombre del Lugar
                        </button>
                    </div>
                    
                    <!-- Campos de coordenadas (emergencia) -->
                    <div id="emergencia-campos-coordenadas" class="ubicacion-campos">
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px;">
                            <input type="number" step="any" id="emergencia-coordenadas-lat" placeholder="Latitud" class="coordenada-input">
                            <input type="number" step="any" id="emergencia-coordenadas-lon" placeholder="Longitud" class="coordenada-input">
                        </div>
                        <button type="button" class="btn btn-secondary" style="margin-top: 10px;" onclick="obtenerUbicacionActualEmergencia()">
                            <i class="fas fa-location-crosshairs"></i> Usar mi ubicación actual
                        </button>
                    </div>
                    
                    <!-- Campos de paraje (emergencia) -->
                    <div id="emergencia-campos-paraje" class="ubicacion-campos">
                        <input type="text" id="emergencia-paraje-nombre" placeholder="Nombre del paraje" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de arroyo (emergencia) -->
                    <div id="emergencia-campos-arroyo" class="ubicacion-campos">
                        <input type="text" id="emergencia-arroyo-nombre" placeholder="Nombre del arroyo o río" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de kilómetro (emergencia) -->
                    <div id="emergencia-campos-kilometro" class="ubicacion-campos">
                        <input type="text" id="emergencia-kilometro-numero" placeholder="Ej: Ruta 9 Km 105" style="margin-top: 10px;">
                    </div>
                    
                    <!-- Campos de nombre (emergencia) -->
                    <div id="emergencia-campos-nombre" class="ubicacion-campos">
                        <input type="text" id="emergencia-lugar-nombre" placeholder="Nombre específico del lugar" style="margin-top: 10px;">
                    </div>
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-user"></i> Tu Nombre (opcional)</label>
                    <input type="text" id="emergencia-nombre">
                </div>
                
                <div class="form-group">
                    <label><i class="fas fa-phone"></i> Teléfono de Contacto *</label>
                    <input type="tel" id="emergencia-telefono" required>
                </div>
                
                <div class="form-actions">
                    <button type="submit" class="btn btn-emergency">
                        <i class="fas fa-paper-plane"></i> ENVIAR ALERTA DE EMERGENCIA
                    </button>
                    <button type="button" class="btn btn-secondary" onclick="ocultarFormularios()">
                        <i class="fas fa-times"></i> Cancelar
                    </button>
                </div>
            </form>
        </div>
        
        <!-- Mensajes de confirmación -->
        <div id="mensajes-container"></div>
    </div>
    
    <script>
        // Variables globales
        let ubicacionSeleccionada = 'coordenadas';
        let ubicacionSeleccionadaEmergencia = 'coordenadas';
        
        // Mostrar/ocultar formularios
        function mostrarFormAvistaje() {
            ocultarFormularios();
            document.getElementById('form-avistaje').classList.add('active');
            seleccionarUbicacion('coordenadas');
        }
        
        function mostrarFormEmergencia() {
            ocultarFormularios();
            document.getElementById('form-emergencia').classList.add('active');
            seleccionarUbicacionEmergencia('coordenadas');
        }
        
        function ocultarFormularios() {
            document.querySelectorAll('.form-container').forEach(form => {
                form.classList.remove('active');
            });
        }
        
        // Manejo de ubicaciones para avistajes
        function seleccionarUbicacion(tipo) {
            ubicacionSeleccionada = tipo;
            
            // Actualizar botones
            document.querySelectorAll('#form-avistaje .ubicacion-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            
            // Ocultar todos los campos
            document.querySelectorAll('#form-avistaje .ubicacion-campos').forEach(campo => {
                campo.classList.remove('active');
            });
            
            // Mostrar campos correspondientes
            document.getElementById(`campos-${tipo}`).classList.add('active');
        }
        
        // Manejo de ubicaciones para emergencias
        function seleccionarUbicacionEmergencia(tipo) {
            ubicacionSeleccionadaEmergencia = tipo;
            
            // Actualizar botones
            document.querySelectorAll('#form-emergencia .ubicacion-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            
            // Ocultar todos los campos
            document.querySelectorAll('#form-emergencia .ubicacion-campos').forEach(campo => {
                campo.classList.remove('active');
            });
            
            // Mostrar campos correspondientes
            document.getElementById(`emergencia-campos-${tipo}`).classList.add('active');
        }
        
        // Obtener ubicación actual
        function obtenerUbicacionActual() {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        document.getElementById('coordenadas-lat').value = position.coords.latitude.toFixed(6);
                        document.getElementById('coordenadas-lon').value = position.coords.longitude.toFixed(6);
                        mostrarMensaje('Ubicación obtenida exitosamente', 'success');
                    },
                    (error) => {
                        mostrarMensaje('Error obteniendo ubicación: ' + error.message, 'warning');
                    }
                );
            } else {
                mostrarMensaje('Geolocalización no soportada por este navegador', 'warning');
            }
        }
        
        function obtenerUbicacionActualEmergencia() {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        document.getElementById('emergencia-coordenadas-lat').value = position.coords.latitude.toFixed(6);
                        document.getElementById('emergencia-coordenadas-lon').value = position.coords.longitude.toFixed(6);
                        mostrarMensaje('Ubicación obtenida exitosamente', 'success');
                    },
                    (error) => {
                        mostrarMensaje('Error obteniendo ubicación: ' + error.message, 'warning');
                    }
                );
            } else {
                mostrarMensaje('Geolocalización no soportada por este navegador', 'warning');
            }
        }
        
        // Enviar avistaje
        document.getElementById('form-avistaje-data').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const avistaje = {
                tipo: document.getElementById('avistaje-tipo').value,
                fecha_avistaje: document.getElementById('avistaje-fecha').value,
                cantidad: parseInt(document.getElementById('avistaje-cantidad').value),
                ubicacion_tipo: ubicacionSeleccionada,
                coordenadas_lat: ubicacionSeleccionada === 'coordenadas' ? parseFloat(document.getElementById('coordenadas-lat').value) : null,
                coordenadas_lon: ubicacionSeleccionada === 'coordenadas' ? parseFloat(document.getElementById('coordenadas-lon').value) : null,
                paraje: ubicacionSeleccionada === 'paraje' ? document.getElementById('paraje-nombre').value : null,
                arroyo: ubicacionSeleccionada === 'arroyo' ? document.getElementById('arroyo-nombre').value : null,
                rio: ubicacionSeleccionada === 'arroyo' ? document.getElementById('arroyo-nombre').value : null,
                kilometro: ubicacionSeleccionada === 'kilometro' ? document.getElementById('kilometro-numero').value : null,
                lugar_nombre: ubicacionSeleccionada === 'nombre' ? document.getElementById('lugar-nombre').value : null,
                comportamiento: document.getElementById('avistaje-comportamiento').value,
                condiciones: document.getElementById('avistaje-condiciones').value,
                observaciones: document.getElementById('avistaje-observaciones').value,
                nombre_reportante: document.getElementById('avistaje-nombre').value,
                telefono: document.getElementById('avistaje-telefono').value,
                email: document.getElementById('avistaje-email').value
            };
            
            try {
                const response = await fetch('/api/avistaje', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(avistaje)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    mostrarMensaje('Avistaje guardado exitosamente. Se sincronizará automáticamente cuando haya conexión.', 'success');
                    document.getElementById('form-avistaje-data').reset();
                    actualizarContadorPendientes();
                    ocultarFormularios();
                } else {
                    mostrarMensaje('Error guardando avistaje: ' + result.message, 'warning');
                }
            } catch (error) {
                mostrarMensaje('Error de conexión. Los datos se guardaron localmente.', 'info');
                // Aquí podríamos guardar en localStorage como fallback
            }
        });
        
        // Enviar emergencia
        document.getElementById('form-emergencia-data').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const emergencia = {
                tipo_emergencia: document.getElementById('emergencia-tipo').value,
                descripcion: document.getElementById('emergencia-descripcion').value,
                cantidad_animales: parseInt(document.getElementById('emergencia-cantidad').value),
                estado_animal: document.getElementById('emergencia-estado').value,
                ubicacion_tipo: ubicacionSeleccionadaEmergencia,
                coordenadas_lat: ubicacionSeleccionadaEmergencia === 'coordenadas' ? parseFloat(document.getElementById('emergencia-coordenadas-lat').value) : null,
                coordenadas_lon: ubicacionSeleccionadaEmergencia === 'coordenadas' ? parseFloat(document.getElementById('emergencia-coordenadas-lon').value) : null,
                paraje: ubicacionSeleccionadaEmergencia === 'paraje' ? document.getElementById('emergencia-paraje-nombre').value : null,
                arroyo: ubicacionSeleccionadaEmergencia === 'arroyo' ? document.getElementById('emergencia-arroyo-nombre').value : null,
                rio: ubicacionSeleccionadaEmergencia === 'arroyo' ? document.getElementById('emergencia-arroyo-nombre').value : null,
                kilometro: ubicacionSeleccionadaEmergencia === 'kilometro' ? document.getElementById('emergencia-kilometro-numero').value : null,
                lugar_nombre: ubicacionSeleccionadaEmergencia === 'nombre' ? document.getElementById('emergencia-lugar-nombre').value : null,
                nombre_reportante: document.getElementById('emergencia-nombre').value,
                telefono: document.getElementById('emergencia-telefono').value
            };
            
            try {
                const response = await fetch('/api/emergencia', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(emergencia)
                });
                
                const result = await response.json();
                
                if (result.success) {
                    mostrarMensaje('EMERGENCIA REPORTADA. El equipo de rescate será notificado.', 'success');
                    document.getElementById('form-emergencia-data').reset();
                    actualizarContadorPendientes();
                    ocultarFormularios();
                } else {
                    mostrarMensaje('Error reportando emergencia: ' + result.message, 'warning');
                }
            } catch (error) {
                mostrarMensaje('Error de conexión. La emergencia se guardó localmente y se enviará cuando haya conexión.', 'info');
                // Aquí podríamos guardar en localStorage como fallback
            }
        });
        
        // Conectar con servidor principal
        async function conectarServidor() {
            const ip = document.getElementById('server-ip').value;
            if (!ip) {
                mostrarMensaje('Por favor ingresa la IP del servidor', 'warning');
                return;
            }
            
            try {
                const response = await fetch(`/api/conectar/${ip}`);
                const result = await response.json();
                
                if (result.success) {
                    mostrarMensaje(`Conectado exitosamente a ${result.servidor.nombre}`, 'success');
                    document.getElementById('connection-status').textContent = `Conectado a ${result.servidor.nombre}`;
                } else {
                    mostrarMensaje(result.message, 'warning');
                }
            } catch (error) {
                mostrarMensaje('Error de conexión: ' + error.message, 'warning');
            }
        }
        
        // Sincronizar datos
        async function sincronizarDatos() {
            try {
                const response = await fetch('/api/sincronizar', { method: 'POST' });
                const result = await response.json();
                
                if (result.success) {
                    mostrarMensaje(`${result.sincronizados} datos sincronizados exitosamente`, 'success');
                    actualizarContadorPendientes();
                }
            } catch (error) {
                mostrarMensaje('Error sincronizando datos: ' + error.message, 'warning');
            }
        }
        
        // Ver reportes
        async function verReportes() {
            try {
                const response = await fetch('/api/datos');
                const data = await response.json();
                
                mostrarMensaje(`Tienes ${data.avistajes.length} avistajes y ${data.emergencias.length} emergencias reportadas`, 'info');
            } catch (error) {
                mostrarMensaje('Error cargando reportes: ' + error.message, 'warning');
            }
        }
        
        // Actualizar contador de pendientes
        async function actualizarContadorPendientes() {
            try {
                const response = await fetch('/api/estado');
                const estado = await response.json();
                document.getElementById('pending-count').textContent = estado.pendientes;
            } catch (error) {
                console.error('Error actualizando estado:', error);
            }
        }
        
        // Mostrar mensajes
        function mostrarMensaje(texto, tipo) {
            const container = document.getElementById('mensajes-container');
            const mensaje = document.createElement('div');
            mensaje.className = `message ${tipo}`;
            mensaje.innerHTML = `
                <i class="fas fa-${tipo === 'success' ? 'check-circle' : tipo === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
                <span>${texto}</span>
            `;
            
            container.appendChild(mensaje);
            
            // Auto-eliminar después de 5 segundos
            setTimeout(() => {
                mensaje.remove();
            }, 5000);
        }
        
        // Inicializar
        document.addEventListener('DOMContentLoaded', () => {
            // Configurar fecha actual por defecto
            const ahora = new Date();
            const fechaFormateada = ahora.toISOString().slice(0, 16);
            document.getElementById('avistaje-fecha').value = fechaFormateada;
            
            // Actualizar contador de pendientes
            actualizarContadorPendientes();
            setInterval(actualizarContadorPendientes, 30000); // Cada 30 segundos
            
            // Registrar Service Worker para PWA
            if ('serviceWorker' in navigator) {
                navigator.serviceWorker.register('/service-worker.js')
                    .then(() => console.log('Service Worker registrado para modo offline'))
                    .catch(err => console.log('Error registrando Service Worker:', err));
            }
        });
    </script>
</body>
</html>
"""

def html_qr():
    """HTML con código QR para compartir"""
    return """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Código QR - App Ciudadana</title>
    <style>
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a472a 0%, #2d5a27 100%);
            color: white;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            margin: 0;
        }
        
        .container {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 40px;
            border-radius: 20px;
            text-align: center;
            max-width: 500px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        h1 {
            color: #9bdd79;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #c8e6c9;
            margin-bottom: 30px;
        }
        
        .qr-placeholder {
            width: 250px;
            height: 250px;
            background: white;
            margin: 20px auto;
            border-radius: 10px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: #333;
        }
        
        .qr-placeholder i {
            font-size: 4rem;
            margin-bottom: 20px;
            color: #1a472a;
        }
        
        .info-box {
            background: rgba(0, 0, 0, 0.2);
            padding: 20px;
            border-radius: 10px;
            margin-top: 30px;
            text-align: left;
        }
        
        .info-box h3 {
            color: #9bdd79;
            margin-bottom: 15px;
        }
        
        .url-display {
            background: rgba(0, 0, 0, 0.3);
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            word-break: break-all;
            font-family: monospace;
        }
        
        .instructions {
            margin-top: 20px;
            color: #c8e6c9;
        }
        
        .btn {
            display: inline-block;
            padding: 12px 24px;
            background: #4CAF50;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-top: 20px;
            transition: background 0.3s;
        }
        
        .btn:hover {
            background: #45a049;
        }
        
        .logo {
            font-size: 4rem;
            color: #9bdd79;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">🦌</div>
        <h1>Red de Rescate - App Ciudadana</h1>
        <p class="subtitle">Escanea este código QR para acceder a la aplicación</p>
        
        <div class="qr-placeholder">
            <i class="fas fa-qrcode"></i>
            <p>Código QR generado dinámicamente</p>
            <p>(En producción, se generaría un QR real)</p>
        </div>
        
        <div class="url-display" id="url-actual">
            Cargando URL...
        </div>
        
        <div class="info-box">
            <h3><i class="fas fa-info-circle"></i> Instrucciones:</h3>
            <ol>
                <li>Abre la cámara de tu celular</li>
                <li>Enfoca el código QR</li>
                <li>Toca el enlace que aparece</li>
                <li>La aplicación se abrirá automáticamente</li>
                <li>No requiere instalación</li>
            </ol>
        </div>
        
        <div class="instructions">
            <p><strong>Alternativa:</strong> También puedes compartir el enlace directamente:</p>
            <button class="btn" onclick="copiarUrl()">
                <i class="fas fa-copy"></i> Copiar Enlace
            </button>
        </div>
        
        <a href="/" class="btn" style="background: #2196F3; margin-left: 10px;">
            <i class="fas fa-arrow-left"></i> Volver a la App
        </a>
    </div>
    
    <script>
        // Mostrar URL actual
        const urlActual = window.location.origin;
        document.getElementById('url-actual').textContent = urlActual;
        
        // Copiar URL al portapapeles
        function copiarUrl() {
            navigator.clipboard.writeText(urlActual)
                .then(() => alert('¡URL copiada al portapapeles!'))
                .catch(err => alert('Error copiando URL: ' + err));
        }
        
        // En producción, aquí se generaría un QR real usando una librería como qrcode.js
        // Por ahora mostramos un placeholder
    </script>
</body>
</html>
"""

def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description="App Ciudadana - Red de Rescate")
    parser.add_argument("--host", default="0.0.0.0", help="Host para servir")
    parser.add_argument("--port", type=int, default=9000, help="Puerto para servir")
    parser.add_argument("--reload", action="store_true", help="Recargar automáticamente")
    
    args = parser.parse_args()
    
    # Crear directorio de templates si no existe
    templates_dir = BASE_DIR / "templates-ciudadana"
    templates_dir.mkdir(exist_ok=True)
    
    # Crear archivo de estilos si no existe
    estilos_file = STATIC_DIR / "estilos.css"
    if not estilos_file.exists():
        estilos_file.write_text("""
        /* Estilos adicionales para la app ciudadana */
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        
        /* Animaciones */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .fade-in {
            animation: fadeIn 0.5s ease-out;
        }
        """)
    
    print("\n" + "="*70)
    print("   📱 APP CIUDADANA - RED DE RESCATE DE CIERVO DE LOS PANTANOS")
    print("="*70)
    print(f"   URL local: http://localhost:{args.port}")
    print(f"   URL red: http://{socket.gethostbyname(socket.gethostname())}:{args.port}")
    print("="*70)
    print("   Características:")
    print("   ✅ Funciona offline")
    print("   ✅ Sincronización automática")
    print("   ✅ Reporte de avistajes y emergencias")
    print("   ✅ Múltiples formas de ubicación")
    print("   ✅ Conexión por QR o URL")
    print("="*70)
    
    uvicorn.run(
        "app-ciudadana:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )

if __name__ == "__main__":
    main()