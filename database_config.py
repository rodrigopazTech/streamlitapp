# 🚀 Configuración de Base de Datos para Streamlit Cloud
# 
# Este archivo muestra cómo configurar la conexión a diferentes proveedores de PostgreSQL gratuitos
# 
# OPCIÓN 1: Supabase (Recomendado para estudiantes)
# 1. Crear cuenta en https://supabase.com
# 2. Crear nuevo proyecto
# 3. Ir a Settings > Database
# 4. Copiar connection string
# 5. En Streamlit Cloud: Settings > Secrets > Add secrets
# 
# Formato de secrets.toml para Supabase:
# [postgres]
# host = "db.xxx.supabase.co"
# port = 5432
# database = "postgres"
# username = "postgres"
# password = "tu_password_supabase"

# OPCIÓN 2: ElephantSQL
# 1. Crear cuenta en https://www.elephantsql.com
# 2. Crear instancia gratuita (Tiny Turtle - 20MB)
# 3. Copiar URL de conexión
# 
# Formato de secrets.toml para ElephantSQL:
# [postgres]
# url = "postgres://usuario:password@raja.db.elephantsql.com/database"

# OPCIÓN 3: Railway
# 1. Crear cuenta en https://railway.app
# 2. Deploy PostgreSQL template
# 3. Copiar variables de conexión
# 
# Formato de secrets.toml para Railway:
# [postgres]
# host = "containers-us-west-xxx.railway.app"
# port = 6543
# database = "railway"
# username = "postgres" 
# password = "tu_password_railway"

import streamlit as st

# Función para obtener configuración desde secrets
def get_db_config():
    """
    Obtiene la configuración de la base de datos desde Streamlit secrets
    o variables de entorno para desarrollo local.
    """
    try:
        # En Streamlit Cloud, usar secrets
        if "postgres" in st.secrets:
            if "url" in st.secrets.postgres:
                # ElephantSQL style (URL completa)
                return {"url": st.secrets.postgres.url}
            else:
                # Supabase/Railway style (parámetros separados)
                return {
                    "host": st.secrets.postgres.host,
                    "port": st.secrets.postgres.port,
                    "database": st.secrets.postgres.database,
                    "username": st.secrets.postgres.username,
                    "password": st.secrets.postgres.password,
                }
    except Exception as e:
        st.error(f"Error leyendo configuración: {e}")
        
    # Fallback para desarrollo local con Docker
    return {
        "host": "localhost",
        "port": 5432,
        "database": "postgres",
        "username": "admin",
        "password": "adminpass",
    }

# Ejemplo de uso:
# config = get_db_config()
# if "url" in config:
#     # Usar URL completa
#     connection_string = config["url"]
# else:
#     # Construir connection string
#     connection_string = f"postgresql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"