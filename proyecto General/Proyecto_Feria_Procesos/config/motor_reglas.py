# config/motor_reglas.py
from config.conexion_db import obtener_conexion

# Constantes rígidas del POE Técnico de la planta
TEMP_MIN_ESTABLE = 178.0
TEMP_MAX_ESTABLE = 182.0
TEMP_LIMITE_CRITICO = 185.0
PRESION_MIN_ESTABLE = 3.0

def evaluar_limites_poe(temperatura, presion):
    """
    Analiza las variables físicas e identifica el estado del proceso
    y el tipo de desviación operativa o humana.
    Return: (estado, variable_desviada, descripcion_poe)
    """
    # 1. Evaluación de Escenarios Críticos (Reactivos)
    if temperatura > TEMP_LIMITE_CRITICO:
        return "CRITICO", "TEMPERATURA", f"Temperatura Crítica ({temperatura}°C). Riesgo inminente de quemado de película polimérica."
    
    if presion < 2.50:
        return "CRITICO", "PRESION", f"Presión Peligrosa ({presion} bar). Detención de línea por caída neumática estructural."

    # 2. Evaluación de Escenarios Preventivos (Enfoque en Mano de Obra / Operario Nuevo)
    if TEMP_MAX_ESTABLE < temperatura <= TEMP_LIMITE_CRITICO:
        return "PREVENTIVO", "TEMPERATURA", "Pre-alerta Térmica: Fluctuación por cadencia irregular en el pedal. Estabilizar ritmo de sellado."
        
    if temperatura < TEMP_MIN_ESTABLE:
        return "PREVENTIVO", "TEMPERATURA", "Pre-alerta Térmica: Cuchilla fría. Riesgo de empaque abierto por falta de fusión."

    if presion < PRESION_MIN_ESTABLE:
        return "PREVENTIVO", "PRESION", "Pre-alerta de Presión: Desviación por jaloneo prematuro de la bolsa. No tensionar el plástico."

    # 3. Estado Óptimo
    return "ESTABLE", "NINGUNA", "Proceso operando bajo estándares óptimos de calidad y métodos."

def registrar_alerta_en_sql(id_maquina, estado, variable, valor, descripcion):
    """
    Escribe en la tabla 'RegistroAlertas' de SQL Server para auditoría del supervisor.
    """
    # Evitar guardar registros si el estado es estable
    if estado == "ESTABLE":
        return
        
    conn = obtener_conexion()
    if conn:
        try:
            cursor = conn.cursor()
            query = """
                INSERT INTO RegistroAlertas (id_maquina, estado_disparado, variable_desviada, valor_lectura, descripcion_poe)
                VALUES (?, ?, ?, ?, ?);
            """
            cursor.execute(query, (id_maquina, estado, variable, valor, descripcion))
            conn.commit()
            print(f"⚠️ [ALERTA GRABADA EN SQL] -> Estado: {estado} | Motivo: {variable} ({valor})")
        except Exception as e:
            print(f"Error al registrar alerta en base de datos: {e}")
        finally:
            conn.close()