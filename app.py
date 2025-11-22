# Importar Streamlit para crear la interfaz web interactiva de la aplicación.
import streamlit as st

# Importar psycopg2 para establecer conexiones y ejecutar consultas en la base de datos PostgreSQL.
import psycopg2

# Importar pandas para manipulación y análisis de datos, incluyendo la lectura de archivos Excel.
import pandas as pd

# Importar matplotlib para crear gráficos, aunque en este código se usa principalmente para compatibilidad.
import matplotlib.pyplot as plt

# EXCEL: Importar create_engine de SQLAlchemy, una librería para ORM y operaciones de base de datos en Python, que permite interactuar con bases de datos usando objetos Python en lugar de SQL crudo.
from sqlalchemy import create_engine

# Pandas ocupa openyxl para decodificar el archivo
import openpyxl

# Configuración de la página
st.set_page_config(
    page_title="Panel de PostgreSQL + Streamlit", 
    layout="wide",
    page_icon="🚀"
)

# Título principal
st.title("🚀 Streamlit + PostgreSQL - App Educativa")

# Mensaje de información sobre la configuración
st.info("""
📚 **Para Estudiantes**: Esta app demuestra conceptos de Python, bases de datos y desarrollo web.
🔧 **Configuración**: La app detecta automáticamente si está en desarrollo local o en la nube.
""")

# -------------------------------------
# Configuración de Base de Datos
# -------------------------------------

def get_db_config():
    """
    Obtiene la configuración de la base de datos.
    Prioriza Streamlit secrets (cloud) sobre configuración local.
    """
    try:
        # Intentar leer configuración de Streamlit Cloud
        if hasattr(st, 'secrets') and "postgres" in st.secrets:
            config = st.secrets.postgres
            
            # Verificar si es URL completa (ElephantSQL style)
            if "url" in config:
                return {"connection_string": config.url}
            else:
                # Parámetros separados (Supabase/Railway style)
                return {
                    "host": config.host,
                    "port": config.get("port", 5432),
                    "database": config.database,
                    "user": config.username,
                    "password": config.password
                }
    except Exception as e:
        # Si hay error con secrets, usar configuración local
        pass
    
    # Configuración por defecto para desarrollo local (Docker)
    return {
        "host": "postgres",  # nombre del servicio en docker-compose
        "port": 5432,
        "database": "postgres",
        "user": "admin", 
        "password": "adminpass"
    }

def get_connection():
    """
    Crea una conexión a PostgreSQL usando la configuración apropiada.
    """
    config = get_db_config()
    
    try:
        if "connection_string" in config:
            # Usar URL completa (ElephantSQL)
            import urllib.parse as urlparse
            url = urlparse.urlparse(config["connection_string"])
            return psycopg2.connect(
                host=url.hostname,
                port=url.port,
                dbname=url.path[1:],  # Remover '/' inicial
                user=url.username,
                password=url.password
            )
        else:
            # Usar parámetros separados
            return psycopg2.connect(**config)
            
    except Exception as e:
        st.error(f"""
        ❌ **Error de Conexión a la Base de Datos**
        
        **Mensaje**: {str(e)}
        
        **Posibles Soluciones**:
        - 🔧 Verificar configuración en `.streamlit/secrets.toml`
        - 🌐 Comprobar conexión a internet
        - 🔑 Validar credenciales de base de datos
        - 🏠 Si es local, ejecutar `docker-compose up -d`
        """)
        return None

def get_engine():
    """
    Crea un engine de SQLAlchemy para pandas.to_sql().
    """
    config = get_db_config()
    
    try:
        if "connection_string" in config:
            return create_engine(config["connection_string"])
        else:
            connection_string = f"postgresql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
            return create_engine(connection_string)
    except Exception as e:
        st.error(f"Error creando engine SQLAlchemy: {e}")
        return None

# Crear engine global para pandas operations
engine = get_engine()

# -------------------------------------
# Query Helpers
# -------------------------------------
def fetch_query(query, params=None):
    """
    Ejecuta una consulta SELECT y retorna un DataFrame.
    """
    conn = get_connection()
    if conn is None:
        return pd.DataFrame()  # DataFrame vacío si no hay conexión
    
    try:
        df = pd.read_sql(query, conn, params=params)
        return df
    except Exception as e:
        st.error(f"Error ejecutando consulta: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def execute_query(query, params=None):
    """
    Ejecuta una consulta INSERT/UPDATE/DELETE.
    """
    conn = get_connection()
    if conn is None:
        return False
        
    cur = conn.cursor()
    try:
        cur.execute(query, params)
        conn.commit()
        st.success("✅ Consulta ejecutada exitosamente")
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"❌ Error: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def check_database_connection():
    """
    Verifica si la conexión a la base de datos funciona.
    """
    conn = get_connection()
    if conn is None:
        return False
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        return True
    except:
        return False
    finally:
        if conn:
            conn.close()

# -------------------------------------
# Verificación inicial de conexión
# -------------------------------------
if not check_database_connection():
    st.error("""
    🚨 **No se puede conectar a la base de datos**
    
    **Para desarrollo local**:
    ```bash
    docker-compose up -d postgres
    ```
    
    **Para Streamlit Cloud**:
    1. Configurar secrets en Settings > Secrets
    2. Verificar credenciales de la base de datos
    """)
    st.stop()

# Mensaje de éxito
st.success("🟢 Conectado a la base de datos PostgreSQL")

# -------------------------------------
# Inicialización de tablas (solo si no existen)
# -------------------------------------
def initialize_tables():
    """
    Crea las tablas necesarias si no existen.
    """
    tables_sql = """
    -- Crear tabla customers si no existe
    CREATE TABLE IF NOT EXISTS customers (
        customer_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Crear tabla products si no existe  
    CREATE TABLE IF NOT EXISTS products (
        product_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        category VARCHAR(50),
        price DECIMAL(10,2),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Crear tabla sales si no existe
    CREATE TABLE IF NOT EXISTS sales (
        sale_id SERIAL PRIMARY KEY,
        customer_id INTEGER REFERENCES customers(customer_id),
        product_id INTEGER REFERENCES products(product_id),
        quantity INTEGER NOT NULL,
        sale_date DATE DEFAULT CURRENT_DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Insertar datos de ejemplo si las tablas están vacías
    INSERT INTO customers (name, email) 
    SELECT 'Juan Pérez', 'juan@example.com'
    WHERE NOT EXISTS (SELECT 1 FROM customers);
    
    INSERT INTO customers (name, email) 
    SELECT 'María García', 'maria@example.com'  
    WHERE NOT EXISTS (SELECT 1 FROM customers WHERE email = 'maria@example.com');
    
    INSERT INTO products (name, category, price)
    SELECT 'Laptop HP', 'tecnología', 15000.00
    WHERE NOT EXISTS (SELECT 1 FROM products);
    
    INSERT INTO products (name, category, price)
    SELECT 'Detergente', 'limpieza', 45.50
    WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = 'Detergente');
    
    INSERT INTO sales (customer_id, product_id, quantity, sale_date)
    SELECT 1, 1, 2, CURRENT_DATE
    WHERE NOT EXISTS (SELECT 1 FROM sales);
    """
    
    conn = get_connection()
    if conn:
        cur = conn.cursor()
        try:
            # Ejecutar cada statement por separado
            for statement in tables_sql.split(';'):
                if statement.strip():
                    cur.execute(statement)
            conn.commit()
            st.info("🔧 Tablas inicializadas correctamente")
        except Exception as e:
            st.warning(f"Info: {e}")
        finally:
            cur.close()
            conn.close()

# Inicializar tablas al cargar la app
initialize_tables()

# -------------------------------------
# Sidebar menu
# -------------------------------------
st.sidebar.title("🎓 Menú de Aprendizaje")
st.sidebar.markdown("""
Cada opción demuestra diferentes conceptos de Python:
- 🔍 **DataFrames y consultas SQL**
- 💻 **Manejo de excepciones** 
- ➕ **Operaciones CRUD**
- 📊 **Procesamiento de archivos**
- 📈 **Visualización de datos**
""")

menu = st.sidebar.radio(
    "Elegir Acción", 
    [
        "Vista Previa de Tablas", 
        "Consulta Personalizada", 
        "Insertar Datos", 
        "Actualizar Datos", 
        "Eliminar Datos", 
        "Conectar Excel", 
        "Dashboard de Ventas"
    ]
)

# -------------------------------------
# 1. Preview first 10 rows of a table
# -------------------------------------
if menu == "Vista Previa de Tablas":
    st.subheader("🔍 Vista Previa de las Primeras 10 Filas")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        table_name = st.text_input(
            "Introducir nombre de tabla", 
            "customers",
            help="Tablas disponibles: customers, products, sales"
        )
    
    with col2:
        st.markdown("**Tablas disponibles:**")
        st.markdown("• `customers`\n• `products`\n• `sales`")
    
    if st.button("Mostrar Datos", type="primary"):
        with st.spinner("Cargando datos..."):
            try:
                df = fetch_query(f"SELECT * FROM {table_name} LIMIT 10;")
                if not df.empty:
                    st.success(f"📊 Mostrando {len(df)} registros de `{table_name}`")
                    st.dataframe(df, use_container_width=True)
                    
                    # Información adicional
                    st.info(f"""
                    📈 **Estadísticas**: 
                    - Filas: {len(df)}
                    - Columnas: {len(df.columns)}
                    - Columnas: {', '.join(df.columns)}
                    """)
                else:
                    st.warning(f"La tabla `{table_name}` existe pero está vacía")
            except Exception as e:
                st.error(f"❌ Error: {e}")

# -------------------------------------
# 2. Run custom query
# -------------------------------------
elif menu == "Consulta Personalizada":
    st.subheader("💻 Ejecutar una Consulta SQL")
    
    # Ejemplos de consultas
    st.markdown("**💡 Ejemplos de consultas:**")
    examples = {
        "Básica - Todos los customers": "SELECT * FROM customers LIMIT 5;",
        "JOIN - Ventas con nombres": """SELECT c.name, p.name as producto, s.quantity, s.sale_date 
FROM sales s 
JOIN customers c ON s.customer_id = c.customer_id 
JOIN products p ON s.product_id = p.product_id;""",
        "Agregación - Ventas por categoría": """SELECT p.category, SUM(s.quantity * p.price) as total_sales
FROM sales s 
JOIN products p ON s.product_id = p.product_id 
GROUP BY p.category;"""
    }
    
    selected_example = st.selectbox("Seleccionar ejemplo:", ["Escribir consulta personalizada"] + list(examples.keys()))
    
    if selected_example != "Escribir consulta personalizada":
        default_query = examples[selected_example]
    else:
        default_query = "SELECT * FROM customers LIMIT 5;"
    
    query = st.text_area(
        "Escribe tu consulta SQL", 
        default_query,
        height=150,
        help="Tip: Usa LIMIT para consultas grandes"
    )
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Ejecutar Consulta", type="primary"):
            with st.spinner("Ejecutando consulta..."):
                try:
                    df = fetch_query(query)
                    if not df.empty:
                        st.success(f"✅ Consulta ejecutada - {len(df)} filas retornadas")
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.info("Consulta ejecutada - Sin resultados")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
    
    with col2:
        if st.button("Limpiar consulta"):
            st.rerun()

# -------------------------------------
# 3. Insert data
# -------------------------------------
elif menu == "Insertar Datos":
    st.subheader("➕ Insertar Nuevo Producto Ejemplo")
    
    with st.form("insert_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            product_id = st.number_input("ID de Producto", min_value=1, step=1, value=100)
            name = st.text_input("Nombre del Producto", placeholder="Ej: iPhone 15")
        
        with col2:
            category = st.selectbox("Categoría", ["tecnología", "limpieza", "alimentación", "vehiculos", "otro"])
            price = st.number_input("Precio", min_value=0.0, step=0.01, value=100.0)
        
        submitted = st.form_submit_button("Insertar Producto", type="primary")
        
        if submitted:
            if name:  # Validar que el nombre no esté vacío
                query = """
                    INSERT INTO products (product_id, name, category, price)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (product_id) DO NOTHING;
                """
                success = execute_query(query, (product_id, name, category, price))
                
                if success:
                    st.balloons()  # Animación divertida para estudiantes
                    
                    # Mostrar el producto insertado
                    with st.expander("Ver producto insertado"):
                        df = fetch_query("SELECT * FROM products WHERE product_id = %s", (product_id,))
                        st.dataframe(df)
            else:
                st.error("❌ El nombre del producto es obligatorio")

# -------------------------------------
# 4. Update data
# -------------------------------------
elif menu == "Actualizar Datos":
    st.subheader("✏️ Actualizar Precio del Producto")
    
    # Mostrar productos existentes
    with st.expander("Ver productos disponibles", expanded=True):
        df_products = fetch_query("SELECT product_id, name, category, price FROM products ORDER BY product_id;")
        st.dataframe(df_products, use_container_width=True)
    
    with st.form("update_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            product_id = st.number_input("ID de Producto a actualizar", min_value=1, step=1)
        
        with col2:
            new_price = st.number_input("Nuevo Precio", min_value=0.0, step=0.01, value=100.0)
        
        submitted = st.form_submit_button("Actualizar Precio", type="primary")
        
        if submitted:
            # Verificar que el producto existe
            check_query = "SELECT name FROM products WHERE product_id = %s;"
            existing = fetch_query(check_query, (product_id,))
            
            if not existing.empty:
                query = "UPDATE products SET price = %s WHERE product_id = %s;"
                success = execute_query(query, (new_price, product_id))
                
                if success:
                    st.success(f"💰 Precio del producto '{existing.iloc[0]['name']}' actualizado a ${new_price}")
            else:
                st.error(f"❌ No existe un producto con ID {product_id}")

# -------------------------------------
# 5. Delete data
# -------------------------------------
elif menu == "Eliminar Datos":
    st.subheader("🗑️ Eliminar Producto")
    
    st.warning("⚠️ Esta acción no se puede deshacer")
    
    # Mostrar productos existentes
    with st.expander("Ver productos disponibles", expanded=True):
        df_products = fetch_query("SELECT product_id, name, category, price FROM products ORDER BY product_id;")
        st.dataframe(df_products, use_container_width=True)
    
    with st.form("delete_product_form"):
        product_id = st.number_input("ID de Producto a eliminar", min_value=1, step=1)
        
        # Checkbox de confirmación
        confirm = st.checkbox("Confirmo que quiero eliminar este producto")
        
        submitted = st.form_submit_button("Eliminar Producto", type="secondary")
        
        if submitted:
            if not confirm:
                st.error("❌ Debes confirmar la eliminación")
            else:
                # Verificar que el producto existe
                check_query = "SELECT name FROM products WHERE product_id = %s;"
                existing = fetch_query(check_query, (product_id,))
                
                if not existing.empty:
                    query = "DELETE FROM products WHERE product_id = %s;"
                    success = execute_query(query, (product_id,))
                    
                    if success:
                        st.success(f"🗑️ Producto '{existing.iloc[0]['name']}' eliminado exitosamente")
                else:
                    st.error(f"❌ No existe un producto con ID {product_id}")

# -------------------------------------
# 6. Excel Upload
# -------------------------------------
elif menu == "Conectar Excel":
    st.subheader("📊 Conectar y Cargar Excel")
    
    st.info("""
    📚 **Concepto educativo**: Esta sección demuestra cómo Python puede leer archivos Excel 
    y convertirlos automáticamente en tablas de base de datos usando pandas y SQLAlchemy.
    """)
    
    uploaded_file = st.file_uploader(
        "Subir archivo Excel", 
        type=["xlsx"],
        help="El archivo debe tener hojas llamadas 'Customers', 'Products', y/o 'Sales'"
    )
    
    if uploaded_file is not None:
        with st.spinner("Procesando archivo Excel..."):
            try:
                # Leer todas las hojas del Excel
                dfs = pd.read_excel(uploaded_file, sheet_name=None)
                
                st.success(f"📄 Archivo leído exitosamente. Hojas encontradas: {list(dfs.keys())}")
                
                # Procesar cada hoja esperada
                for sheet_name in ['Customers', 'Products', 'Sales']:
                    if sheet_name in dfs:
                        df = dfs[sheet_name]
                        
                        st.subheader(f"📋 Hoja: {sheet_name}")
                        
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.dataframe(df.head(10), use_container_width=True)
                        
                        with col2:
                            st.markdown("**📊 Información:**")
                            st.markdown(f"• Filas: {len(df)}")
                            st.markdown(f"• Columnas: {len(df.columns)}")
                            st.markdown("**Columnas:**")
                            for col in df.columns:
                                st.markdown(f"• `{col}`")
                        
                        # Botón para insertar
                        if st.button(f"Insertar datos de {sheet_name}", key=sheet_name):
                            table_name = sheet_name.lower()
                            
                            if engine:
                                try:
                                    df.to_sql(table_name, engine, if_exists='append', index=False)
                                    st.success(f"✅ {len(df)} registros de {sheet_name} insertados exitosamente")
                                    st.balloons()
                                except Exception as e:
                                    st.error(f"❌ Error insertando {sheet_name}: {e}")
                            else:
                                st.error("❌ Error: No hay conexión a la base de datos")
                    else:
                        st.info(f"ℹ️ Hoja '{sheet_name}' no encontrada en el archivo")
                        
            except Exception as e:
                st.error(f"❌ Error procesando archivo: {e}")

# -------------------------------------
# 7. Dashboard de Ventas
# -------------------------------------
elif menu == "Dashboard de Ventas":
    st.subheader("📈 Dashboard Interactivo de Ventas")
    
    st.info("""
    📚 **Conceptos educativos**: Consultas SQL avanzadas (JOIN, GROUP BY, SUM), 
    visualización de datos con matplotlib, y diferentes tipos de gráficos.
    """)
    
    # Verificar que hay datos
    sales_check = fetch_query("SELECT COUNT(*) as count FROM sales;")
    if sales_check.iloc[0]['count'] == 0:
        st.warning("""
        📊 No hay datos de ventas disponibles. 
        
        **Opciones:**
        1. Insertar datos manualmente en la sección "Insertar Datos"
        2. Cargar datos desde Excel en "Conectar Excel"
        """)
        st.stop()
    
    chart_type = st.selectbox(
        "Tipo de Gráfico", 
        ["Ventas por Categoría", "Top 5 Productos", "Ventas por Mes"],
        help="Cada gráfico demuestra diferentes técnicas de SQL y visualización"
    )
    
    if chart_type == "Ventas por Categoría":
        st.markdown("**🔍 Consulta SQL utilizada:**")
        query_code = """
        SELECT p.category, SUM(s.quantity * p.price) as total_sales
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.category
        ORDER BY total_sales DESC;
        """
        st.code(query_code, language="sql")
        
        df = fetch_query(query_code)
        
        if not df.empty:
            # Crear gráfico
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.bar(df['category'], df['total_sales'], 
                         color=['#FF6B35', '#004E89', '#00A8CC', '#A8E6CF'])
            
            ax.set_title('💰 Ventas Totales por Categoría', fontsize=16, fontweight='bold')
            ax.set_xlabel('Categoría', fontsize=12)
            ax.set_ylabel('Ventas Totales ($)', fontsize=12)
            plt.xticks(rotation=45)
            
            # Agregar valores en las barras
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'${height:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Mostrar datos
            st.subheader("📊 Datos Detallados")
            df['total_sales'] = df['total_sales'].apply(lambda x: f"${x:,.2f}")
            st.dataframe(df, use_container_width=True)
            
        else:
            st.warning("No hay datos suficientes para generar el gráfico")
    
    elif chart_type == "Top 5 Productos":
        st.markdown("**🔍 Consulta SQL utilizada:**")
        query_code = """
        SELECT p.name, SUM(s.quantity) as total_quantity, 
               SUM(s.quantity * p.price) as total_revenue
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_quantity DESC
        LIMIT 5;
        """
        st.code(query_code, language="sql")
        
        df = fetch_query(query_code)
        
        if not df.empty:
            fig, ax = plt.subplots(figsize=(10, 6))
            bars = ax.barh(df['name'], df['total_quantity'], color='#00A8CC')
            
            ax.set_title('🏆 Top 5 Productos Más Vendidos', fontsize=16, fontweight='bold')
            ax.set_xlabel('Cantidad Vendida', fontsize=12)
            ax.set_ylabel('Productos', fontsize=12)
            
            # Agregar valores en las barras
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(width, bar.get_y() + bar.get_height()/2.,
                       f'{int(width)}', ha='left', va='center')
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Mostrar datos
            st.subheader("📊 Datos Detallados")
            df['total_revenue'] = df['total_revenue'].apply(lambda x: f"${x:,.2f}")
            st.dataframe(df, use_container_width=True)
            
        else:
            st.warning("No hay datos suficientes para generar el gráfico")
    
    elif chart_type == "Ventas por Mes":
        st.markdown("**🔍 Consulta SQL utilizada:**")
        query_code = """
        SELECT 
            EXTRACT(YEAR FROM s.sale_date) as year,
            EXTRACT(MONTH FROM s.sale_date) as month,
            SUM(s.quantity * p.price) as monthly_sales,
            COUNT(s.sale_id) as num_orders
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY EXTRACT(YEAR FROM s.sale_date), EXTRACT(MONTH FROM s.sale_date)
        ORDER BY year, month;
        """
        st.code(query_code, language="sql")
        
        df = fetch_query(query_code)
        
        if not df.empty:
            # Crear etiqueta de mes
            df['month_label'] = df['year'].astype(str) + '-' + df['month'].astype(str).str.zfill(2)
            
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.plot(df['month_label'], df['monthly_sales'], 
                   marker='o', linewidth=3, markersize=8, color='#FF6B35')
            
            ax.set_title('📈 Evolución de Ventas Mensuales', fontsize=16, fontweight='bold')
            ax.set_xlabel('Mes', fontsize=12)
            ax.set_ylabel('Ventas Totales ($)', fontsize=12)
            plt.xticks(rotation=45)
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Mostrar datos
            st.subheader("📊 Datos Detallados")
            df_display = df[['month_label', 'monthly_sales', 'num_orders']].copy()
            df_display['monthly_sales'] = df_display['monthly_sales'].apply(lambda x: f"${x:,.2f}")
            df_display.columns = ['Mes', 'Ventas Totales', 'Número de Órdenes']
            st.dataframe(df_display, use_container_width=True)
            
        else:
            st.warning("No hay datos suficientes para generar el gráfico")

# -------------------------------------
# Footer educativo
# -------------------------------------
st.markdown("---")
st.markdown("""
### 🎓 **Para Estudiantes**

**Conceptos de Python cubiertos en esta aplicación:**
- 📦 **Importación de librerías** (streamlit, pandas, psycopg2, matplotlib)
- 🔧 **Funciones y parámetros** (fetch_query, execute_query)
- ⚠️ **Manejo de excepciones** (try-except-finally)
- 🔀 **Estructuras de control** (if-elif-else)
- 📊 **DataFrames con Pandas** (.read_sql, .to_sql, .head())
- 🗃️ **Diccionarios** (configuración, sheet_name mapping)
- 🔤 **Manipulación de strings** (.lower(), f-strings)
- 📈 **Visualización de datos** (matplotlib, gráficos de barras/líneas)
- 🗄️ **Conexiones a bases de datos** (psycopg2, SQLAlchemy)

**💡 Ejercicios sugeridos:**
1. Modifica los colores de los gráficos
2. Agrega una nueva tabla "empleados"
3. Crea consultas SQL más complejas
4. Implementa filtros por fechas
""")

st.markdown("""
<div style="text-align: center; color: #666; margin-top: 2rem;">
🚀 Desarrollado con ❤️ para el aprendizaje de Python
</div>
""", unsafe_allow_html=True)