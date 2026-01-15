def html_qr():
    """HTML con código QR dinámico para producción"""
    
    # En producción, usar URL de Render
    if IS_PRODUCTION:
        # Obtener URL base desde variable de entorno
        base_url = os.getenv("RENDER_EXTERNAL_URL", "https://red-rescate.onrender.com")
    else:
        # En desarrollo, usar URL local
        import socket
        hostname = socket.gethostname()
        ip_local = socket.gethostbyname(hostname)
        base_url = f"http://{ip_local}:9000"
    
    # Generar QR con librería (instalar: pip install qrcode[pil])
    try:
        import qrcode
        import io
        import base64
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(base_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convertir a base64
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        qr_html = f'<img src="data:image/png;base64,{img_str}" alt="QR Code" style="width: 200px; height: 200px;">'
        
    except ImportError:
        qr_html = f'<div class="qr-placeholder"><p>URL: {base_url}</p><p>Copiar y pegar en navegador</p></div>'
    
    return f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Código QR - App Ciudadana</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a472a 0%, #2d5a27 100%);
            color: white;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            margin: 0;
        }}
        
        .container {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 40px;
            border-radius: 20px;
            text-align: center;
            max-width: 500px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}
        
        h1 {{
            color: #9bdd79;
            margin-bottom: 10px;
        }}
        
        .subtitle {{
            color: #c8e6c9;
            margin-bottom: 30px;
        }}
        
        .qr-code {{
            width: 250px;
            height: 250px;
            margin: 20px auto;
            background: white;
            padding: 10px;
            border-radius: 10px;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        
        .url-display {{
            background: rgba(0, 0, 0, 0.3);
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            word-break: break-all;
            font-family: monospace;
            font-size: 14px;
        }}
        
        .btn {{
            display: inline-block;
            padding: 12px 24px;
            background: #4CAF50;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-top: 20px;
            transition: background 0.3s;
            border: none;
            cursor: pointer;
        }}
        
        .btn:hover {{
            background: #45a049;
        }}
        
        .logo {{
            font-size: 4rem;
            color: #9bdd79;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">🦌</div>
        <h1>Red de Rescate - App Ciudadana</h1>
        <p class="subtitle">Escanea este código QR para acceder a la aplicación</p>
        
        <div class="qr-code">
            {qr_html}
        </div>
        
        <div class="url-display" id="url-actual">
            {base_url}
        </div>
        
        <button class="btn" onclick="copiarUrl()">
            📋 Copiar Enlace
        </button>
        
        <a href="/" class="btn" style="background: #2196F3; margin-left: 10px;">
            ← Volver a la App
        </a>
    </div>
    
    <script>
        // Copiar URL al portapapeles
        function copiarUrl() {{
            const url = "{base_url}";
            navigator.clipboard.writeText(url)
                .then(() => alert('✅ ¡URL copiada al portapapeles!'))
                .catch(err => alert('❌ Error copiando URL: ' + err));
        }}
        
        // Mostrar alerta si es primera visita
        if (!localStorage.getItem('qr_visited')) {{
            alert('¡Bienvenido! Escanea el QR con tu celular o copia el enlace.');
            localStorage.setItem('qr_visited', 'true');
        }}
    </script>
</body>
</html>
"""