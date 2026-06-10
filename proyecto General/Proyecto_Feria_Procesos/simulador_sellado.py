# simulador_sellado.py
import time
import math
import random
from datetime import datetime
from config.conexion_db import obtener_conexion

# CORRECTO: Solo importamos las reglas y el guardado de alertas desde el módulo de config
from config.motor_reglas import evaluar_limites_poe, registrar_alerta_en_sql

def generar_datos_sensores(segundo_actual):
    """
    Simula la física del proceso de sellado (Mantiene tu lógica matemática intacta)
    """
    id_maquina = "SELLADORA_M01"
    escenario = (segundo_actual // 30) % 3 
    
    if escenario == 0:
        temperatura = round(180.0 + random.uniform(-1.5, 1.5), 2)
        presion = round(3.25 + random.uniform(-0.15, 0.15), 2)
    elif escenario == 1:
        oscilacion = math.sin(segundo_actual * 0.2) * 1.5
        deriva_termica = (segundo_actual % 30) * 0.18
        temperatura = round(180.0 + oscilacion + deriva_termica, 2)
        presion = round(3.20 + random.uniform(-0.2, 0.2), 2)
    else:
        temperatura = round(181.0 + random.uniform(-2.0, 2.0), 2)
        if random.random() < 0.25:
            presion = round(2.40 + random.uniform(-0.1, 0.2), 2)
        else:
            presion = round(3.15 + random.uniform(-0.1, 0.1), 2)

    return id_maquina, temperatura, presion

def ejecutar_simulador():
    print("==========================================================")
    print("🤖 GEMELO DIGITAL ACTIVADO CON MOTOR DE REGLAS PREVENTIVO")
    print("==========================================================")
    print("Registrando telemetría y auditoría en SQL Server... (Ctrl+C para detener)\n")
    
    segundo = 0
    while True:
        try:
            # 1. Generar variables simuladas localmente
            id_maquina, temp, pres = generar_datos_sensores(segundo)
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 2. EVALUACIÓN PREVENTIVA IN-PROCESS
            estado, variable, desc_poe = evaluar_limites_poe(temp, pres)
            
            # 3. Persistencia en la tabla HistorialMonitoreo
            conn = obtener_conexion()
            if conn:
                cursor = conn.cursor()
                query_historial = """
                    INSERT INTO HistorialMonitoreo (fecha_hora, id_maquina, temperatura, presion)
                    VALUES (?, ?, ?, ?);
                """
                cursor.execute(query_historial, (fecha_actual, id_maquina, temp, pres))
                conn.commit()
                conn.close()
                print(f"📌 [{fecha_actual}] {id_maquina} -> Temp: {temp}°C | Presión: {pres} bar | Estado: {estado}")
                
                # 4. Persistencia Automatizada de Alertas si aplica
                valor_origen = temp if variable == "TEMPERATURA" else pres
                registrar_alerta_en_sql(id_maquina, estado, variable, valor_origen, desc_poe)
            else:
                print("⚠️ Buscando conexión con el servidor...")
                
            time.sleep(1)
            segundo += 1
            
        except KeyboardInterrupt:
            print("\n🛑 Simulador detenido por el ingeniero.")
            break
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            time.sleep(2)

if __name__ == "__main__":
    ejecutar_simulador()