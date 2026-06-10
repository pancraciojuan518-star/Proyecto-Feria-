# app_monitoreo.py
import streamlit as st
import pandas as pd
import time
from config.conexion_db import obtener_conexion
from config.motor_reglas import evaluar_limites_poe

# Configuración inicial de la página web
st.set_page_config(page_title="POE Digital - Monitoreo Preventivo", layout="wide")

st.title("🏭 Sistema Inteligente de Monitoreo Preventivo (POE Digital)")
st.subheader("Control de Calidad In-Process y Estandarización de la Mano de Obra")
st.markdown("---")

def extraer_ultimos_datos():
    """
    Consulta SQL Server para extraer los últimos 30 registros 
    para alimentar los gráficos de control de la interfaz.
    """
    conn = obtener_conexion()
    if conn:
        try:
            # Seleccionamos las últimas 30 filas de telemetría industrial
            query = "SELECT TOP 30 * FROM HistorialMonitoreo ORDER BY id_registro DESC;"
            df = pd.read_sql(query, conn)
            conn.close()
            return df
        except Exception as e:
            st.error(f"Error al leer datos desde SQL Server: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

# --- EJECUCIÓN LÓGICA DEL TABLERO ---
df_telemetria = extraer_ultimos_datos()

if not df_telemetria.empty:
    # Invertimos el dataframe para que el gráfico avance cronológicamente hacia la derecha
    df_telemetria = df_telemetria.iloc[::-1]
    
    # Extraer la última fila (el segundo actual del proceso)
    ultimo_registro = df_telemetria.iloc[-1]
    t_actual = float(ultimo_registro['temperatura'])
    p_actual = float(ultimo_registro['presion'])
    maquina = ultimo_registro['id_maquina']
    
    # 1. EVALUACIÓN DE LAS REGLAS DEL POE DIGITAL (Fase 3)
    estado, variable, descripcion_instruccion = evaluar_limites_poe(t_actual, p_actual)
    
    # 2. BLOQUE CENTRAL: MOTOR DE ALERTAS PREVENTIVAS (Poka-Yoke Visual)
    if estado == "ESTABLE":
        st.success(f"✅ **PROCESO ESTABLE** en {maquina}: {descripcion_instruccion}")
    elif estado == "PREVENTIVO":
        st.warning(f"⚠️ **DESVIACIÓN PREVENTIVA (FACTOR HUMANO/MÉTODOS)** en {maquina}\n\n**Diagnóstico del Sistema:** {descripcion_instruccion}")
        # Notificación emergente estilo celular
        st.toast("Pre-alerta operativa detectada", icon="⚠️")
    else:
        st.error(f"🚨 **ALERTA CRÍTICA DE CALIDAD** en {maquina}\n\n**Acción Inmediata:** {descripcion_instruccion}")
        st.toast("¡ALERTA CRÍTICA EN LA ESTACIÓN!", icon="🚨")
        
    st.write("")

    # 3. BLOQUE SUPERIOR: DESPLIEGUE DE KPIs INDUSTRIALES
    col1, col2, col3 = st.columns(3)
    
    # Métrica de Temperatura
    diff_temp = round(t_actual - 180.0, 2)
    col1.metric(
        label="⚡ Temperatura de Cuchilla Superior", 
        value=f"{t_actual} °C", 
        delta=f"{diff_temp} °C vs Óptimo (180°C)",
        delta_color="inverse" if estado != "ESTABLE" else "normal"
    )
    
    # Métrica de Presión
    diff_pres = round(p_actual - 3.25, 2)
    col2.metric(
        label="💨 Presión Neumática del Troquel", 
        value=f"{p_actual} bar", 
        delta=f"{diff_pres} bar vs Óptimo (3.25 bar)"
    )
    
    # Estado del Hardware Simulador
    col3.metric(label="🔌 Estado de Telemetría IoT", value="ACTIVO", delta="Muestreo: 1 Hz")

    # 4. BLOQUE INFERIOR: TRAZABILIDAD Y GRÁFICOS DE CONTROL ESTADÍSTICO
    st.markdown("---")
    st.subheader("📈 Gráficos de Control de Variables In-Process (Últimos 30 segundos)")
    
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.markdown("**Comportamiento Térmico Residual (Evidencia de Ritmo de Pedal)**")
        st.line_chart(data=df_telemetria, x='fecha_hora', y='temperatura')
        
    with col_graf2:
        st.markdown("**Estabilidad de Presión Neumática (Evidencia de Jaloneo Mecánico)**")
        st.line_chart(data=df_telemetria, x='fecha_hora', y='presion')

else:
    st.info("💡 Esperando inicialización del Gemelo Digital. Asegúrate de tener ejecutando el archivo 'simulador_sellado.py' en tu terminal.")

# Botón manual de refresco para simular la actualización en tiempo real en la feria
st.button("🔄 Actualizar Tablero Operativo")