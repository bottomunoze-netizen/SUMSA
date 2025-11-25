import os
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
from flask_cors import CORS # Importamos CORS para permitir la conexión desde Vercel

app = Flask(__name__)
CORS(app) # Habilitamos CORS para todas las rutas

# Render obtendrá esta URL desde la variable de entorno
DATABASE_URL = os.environ.get('DATABASE_URL') 
if not DATABASE_URL:
    print("ADVERTENCIA: DATABASE_URL no está configurada. La DB no funcionará.")
    
# --- REGLAS DE NEGOCIO: CÁLCULO DE PLAZOS (El núcleo de SUMSA) ---
# Lista de feriados (Debe ser actualizada anualmente en producción)
FERIADOS_CHILE = ['2025-01-01', '2025-04-18', '2025-05-01', '2025-05-21', '2025-06-20', '2025-07-16', '2025-08-15', '2025-09-18', '2025-09-19', '2025-10-31', '2025-12-08', '2025-12-25']

def es_dia_habil(fecha):
    # Días hábiles administrativos: Lunes (0) a Viernes (4).
    if fecha.weekday() >= 5: return False
    # Feriados: Comprueba si está en la lista de feriados
    if fecha.strftime('%Y-%m-%d') in FERIADOS_CHILE: return False
    return True

def calcular_fecha_fatal(fecha_inicio, dias_habiles=20):
    """Calcula el plazo fatal sumando solo días hábiles (20 por defecto)"""
    fecha_actual = fecha_inicio + timedelta(days=1) # El plazo corre desde el día siguiente (Art. 135)
    dias_contados = 0
    
    while dias_contados < dias_habiles:
        if es_dia_habil(fecha_actual):
            dias_contados += 1
        if dias_contados < dias_habiles:
            fecha_actual += timedelta(days=1)
            
    return fecha_actual

# --- ENDPOINTS API ---

# ENDPOINT 1: CÁLCULO DE PLAZO (El Frontend lo llamará)
@app.route('/api/plazo', methods=['POST'])
def calcular_plazo_api():
    try:
        data = request.json
        fecha_notificacion_str = data.get('fecha')
        
        # Convertir el string de fecha a objeto date
        fecha_notificacion = datetime.strptime(fecha_notificacion_str, '%Y-%m-%d').date()
        
        plazo_fatal = calcular_fecha_fatal(fecha_notificacion, 20)
        
        # NOTA: En un sistema real, aquí iría el código para insertar el sumario en la DB.
        
        return jsonify({
            'plazo_fatal': plazo_fatal.strftime('%Y-%m-%d'),
            'mensaje': 'Plazo calculado por motor legal.'
        }), 200
    except Exception as e:
        # Esto ayuda a diagnosticar problemas en Render
        print(f"Error en el cálculo: {e}")
        return jsonify({'error': 'Error interno en el motor de cálculo.', 'detalle': str(e)}), 500

# ENDPOINT 2: CREAR SUMARIO (Esqueleto)
# Este endpoint se usaría para el login y la inserción real en la tabla 'sumarios'
@app.route('/api/sumarios', methods=['POST'])
def crear_sumario():
    # ... Lógica de conexión a la base de datos usando 'DATABASE_URL' ...
    return jsonify({'mensaje': 'Funcionalidad de base de datos activa.'}), 201

if __name__ == '__main__':
    # Esto no se ejecuta en Render, sino en tu máquina local si haces pruebas.
    app.run(debug=True)