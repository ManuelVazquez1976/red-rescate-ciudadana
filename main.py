# main.py - Sistema principal de Red de Rescate
import sys
import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Red de Rescate - Sistema Principal", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Sistema de Red de Rescate de Ciervo de los Pantanos"}

@app.get("/api/health")
async def health_check():
    return {
        "status": "online",
        "service": "Red de Rescate",
        "version": "1.0.0",
        "especie": "Ciervo de los Pantanos",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/reportes")
async def obtener_reportes():
    # Simular datos de reportes
    return {
        "avistajes": [],
        "emergencias": [],
        "rescates": []
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)