# config/conexion_db.py
import pyodbc

# Cadena de conexión para SQL Server local con autenticación de Windows
# IMPORTANTE: Si usas SQL Server Express, cambia 'localhost' por 'localhost\\SQLEXPRESS'
CONN_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;" 
    "DATABASE=SistemaMonitoreoPreventivo;"
    "Trusted_Connection=yes;" 
)

def obtener_conexion():
    """Establece y retorna la conexión activa a SQL Server."""
    try:
        conn = pyodbc.connect(CONN_STRING)
        return conn
    except Exception as e:
        print(f"❌ Error crítico de conectividad con SQL Server: {e}")
        return None

# Bloque de prueba local (Solo se ejecuta si corres este archivo directamente)
if __name__ == "__main__":
    print("Probando conexión desde el módulo de configuración...")
    conexion = obtener_conexion()
    if conexion:
        print("✅ Conexión exitosa a SQL Server. Capa de almacenamiento validada.")
        conexion.close()