APP CIUDADANA - RED DE RESCATE DE CIERVO DE LOS PANTANOS
========================================================

📱 APLICACIÓN PARA PARTICIPACIÓN CIUDADANA

CARACTERÍSTICAS PRINCIPALES:
----------------------------
✅ Funciona completamente offline
✅ Sincronización automática cuando hay conexión
✅ Reporte de avistajes con múltiples formas de ubicación
✅ Reporte de emergencias con geolocalización
✅ Conecta con el sistema principal por QR o URL
✅ PWA instalable en celulares

FORMAS DE UBICACIÓN SOPORTADAS:
--------------------------------
1. 📍 Coordenadas GPS (automáticas o manuales)
2. 🏞️ Paraje (nombre del paraje)
3. 🌊 Arroyo/Río (nombre del curso de agua)
4. 🛣️ Kilómetro (referencia de ruta)
5. 🗺️ Nombre del lugar (cualquier referencia)

INSTALACIÓN Y USO:
-------------------

1. 📦 INSTALAR DEPENDENCIAS:
   pip install fastapi uvicorn pydantic

2. 🚀 INICIAR LA APP CIUDADANA:
   python app-ciudadana.py
   
   Opciones:
   python app-ciudadana.py --port 9000
   python app-ciudadana.py --reload

3. 📲 ACCEDER DESDE CELULAR:
   • Misma red WiFi: http://[IP-PC]:9000
   • Escanear código QR en /qr
   • Compartir enlace

4. 🔗 CONECTAR CON SISTEMA PRINCIPAL:
   • Ingresar IP del servidor principal
   • Los datos se sincronizarán automáticamente

5. 📱 INSTALAR COMO APP:
   • Abrir en Chrome/Edge en celular
   • Menú → "Instalar App Ciudadana"
   • Usar como app nativa sin navegador

FLUJO DE TRABAJO OFFLINE:
--------------------------
1. Usuario reporta avistaje/emergencia sin conexión
2. Los datos se guardan localmente en JSON
3. Cuando se detecta conexión, se sincronizan automáticamente
4. El usuario recibe confirmación de sincronización

INTEGRACIÓN CON SISTEMA PRINCIPAL:
-----------------------------------
• La app ciudadana corre en puerto 9000 por defecto
• El sistema principal corre en puerto 8000 por defecto
• Se pueden conectar vía IP de red local
• Los datos se sincronizan via API REST

ESTRUCTURA DE ARCHIVOS:
-----------------------
app-ciudadana.py          # Servidor principal
datos_ciudadana.json      # Base de datos local
static-ciudadana/         # Archivos estáticos
logs/ciudadana.log        # Logs de actividad

SEGURIDAD:
----------
• Datos locales encriptados (pendiente)
• Validación de entrada en servidor
• CORS configurado para desarrollo
• Sin datos sensibles sin conexión

DESPLIEGUE EN PRODUCCIÓN:
-------------------------
1. Configurar HTTPS
2. Habilitar autenticación básica
3. Configurar dominio propio
4. Implementar backup automático
5. Monitoreo de logs

CONTACTOS DE EMERGENCIA INTEGRADOS:
-----------------------------------
• Guardaparques: 0221-4815099
• Sistema de denuncias web oficial
• Alertas automáticas en emergencias

VERSIÓN: 1.0.0
ACTUALIZADO: Enero 2024