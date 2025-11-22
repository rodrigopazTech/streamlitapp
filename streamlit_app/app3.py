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

# =====================================
# REFERENCIA RÁPIDA PARA LA CLASE:
# =====================================
# streamlit: Crear interfaces web (botones, tablas, gráficos)
# psycopg2: Conexión directa a PostgreSQL 
# pandas: Manipular datos (DataFrames, read_excel, to_sql)
# matplotlib: Crear gráficos de barras, líneas, etc.
# sqlalchemy: Motor de BD para operaciones avanzadas (usado por pandas)
# openpyxl: (en requirements.txt) Decodificar archivos Excel .xlsx

st.set_page_config(page_title="Panel de PostgreSQL + Streamlit", layout="wide")
st.title("📊 Streamlit + PostgreSQL + Docker 🚀 por Rod")

# -------------------------------------
# Database Connection
# -------------------------------------
def get_connection():
    return psycopg2.connect(
        host="postgres",   # service name from docker-compose
        port=5432,
        dbname="postgres",
        user="admin",
        password="adminpass"
    )

# EXCEL: Crear el engine de SQLAlchemy, que es la interfaz principal para conectarse y ejecutar operaciones en la base de datos PostgreSQL usando la cadena de conexión. 
# La cadena está compuesta por: protocolo (postgresql://), usuario (admin), contraseña (adminpass), host (postgres, el nombre del servicio en Docker), puerto (5432), y nombre de la base de datos (postgres). 
# Estos datos se obtuvieron de la función get_connection existente.
engine = create_engine("postgresql://admin:adminpass@postgres:5432/postgres")

# -------------------------------------
# Query Helpers
# -------------------------------------
def fetch_query(query, params=None):  # params=None permite pasar parámetros opcionales a la consulta SQL para sustituir placeholders y evitar inyección SQL; si se pasa params, se usa como tupla o lista de valores.
    conn = get_connection()
    try:
        #dataFrame -> Una variable que puede contener una tabla
        df = pd.read_sql(query, conn, params=params)
    finally:
        conn.close()
    return df

def execute_query(query, params=None):
    conn = get_connection()
    cur = conn.cursor()
    try:
        # Proceso o codigo que pudiera
        cur.execute(query, params)
        conn.commit() #Guardar los cambios
        st.success("✅ Consulta ejecutada exitosamente")
    except Exception as e:
        conn.rollback()  #Deshacer los cambios
        st.error(f"❌ Error: {e}")
    finally:
        cur.close()
        conn.close()

# -------------------------------------
# Sidebar menu
# -------------------------------------
# EXCEL: Agregar "Conectar Excel" al menú lateral para acceder a la nueva funcionalidad de carga de Excel.
menu = st.sidebar.radio("Elegir Acción", ["Vista Previa de Tablas", "Consulta Personalizada", "Insertar Datos", "Actualizar Datos", "Eliminar Datos", "Conectar Excel", "Dashboard de Ventas"])

# -------------------------------------
# 1. Preview first 10 rows of a table
# -------------------------------------
if menu == "Vista Previa de Tablas":
    st.subheader("🔍 Vista Previa de las Primeras 10 Filas")
    table_name = st.text_input("Introducir nombre de tabla", "customers")
    if st.button("Mostrar Datos"):
        try:
            df = fetch_query(f"SELECT * FROM {table_name} LIMIT 10;")
            st.dataframe(df)
        except Exception as e:
            st.error(f"Error: {e}")

# -------------------------------------
# 2. Run custom query
# -------------------------------------
elif menu == "Consulta Personalizada":
    st.subheader("💻 Ejecutar una Consulta SQL")
    query = st.text_area("Escribe tu consulta SQL", "SELECT * FROM customers LIMIT 5;")
    if st.button("Ejecutar Consulta"):
        try:
            df = fetch_query(query)
            st.dataframe(df)
        except Exception as e:
            st.error(f"Error: {e}")

# -------------------------------------
# 3. Insert data
# -------------------------------------
elif menu == "Insertar Datos":
    st.subheader("➕ Insertar Nuevo Producto Ejemplo")
    product_id = st.number_input("ID de Producto", min_value=1, step=1)
    name = st.text_input("Nombre del Producto")
    category = st.text_input("Categoría")
    price = st.number_input("Precio", min_value=0.0, step=0.01)

    if st.button("Insertar Producto"):
        query = """
            INSERT INTO products (product_id, name, category, price)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (product_id) DO NOTHING;
        """
        execute_query(query, (product_id, name, category, price))

# -------------------------------------
# 4. Update data
# -------------------------------------
elif menu == "Actualizar Datos":
    st.subheader("✏️ Actualizar Precio del Producto")
    product_id = st.number_input("ID de Producto a actualizar", min_value=1, step=1)
    new_price = st.number_input("Nuevo Precio", min_value=0.0, step=0.01)

    if st.button("Actualizar Precio"):
        query = "UPDATE products SET price = %s WHERE product_id = %s;"
        execute_query(query, (new_price, product_id))

# -------------------------------------
# 5. Delete data
# -------------------------------------
elif menu == "Eliminar Datos":
    st.subheader("🗑️ Eliminar Producto")
    product_id = st.number_input("ID de Producto a eliminar", min_value=1, step=1)

    if st.button("Eliminar Producto"):
        query = "DELETE FROM products WHERE product_id = %s;"
        execute_query(query, (product_id,))

# -------------------------------------
# 6. Conectar Excel - FUNCIONALIDAD COMPLETA
# -------------------------------------
# CLASE: Esta sección demuestra cómo integrar archivos Excel con bases de datos
# Conceptos clave: file_uploader, pandas.read_excel, diccionarios, iteración, manejo de errores

elif menu == "Conectar Excel":
    st.subheader("📊 Conectar y Cargar Excel")
    
    # PASO 1: SUBIR ARCHIVO
    # st.file_uploader() crea un botón para seleccionar archivos del computador
    # type=["xlsx"] restringe solo a archivos Excel (.xlsx)
    uploaded_file = st.file_uploader("Subir archivo Excel", type=["xlsx"])
    
    # PASO 2: VERIFICAR SI HAY ARCHIVO
    # "is not None" significa "si NO está vacío"
    # None = nada/vacío en Python
    # Cuando NO seleccionas archivo → uploaded_file = None
    # Cuando SÍ seleccionas archivo → uploaded_file = <objeto con el archivo>
    if uploaded_file is not None:
        
        # PASO 3: LEER TODAS LAS HOJAS DEL EXCEL
        # pd.read_excel() necesita la librería 'openpyxl' para funcionar
        # sheet_name=None es ESPECIAL: lee TODAS las hojas y las devuelve como DICCIONARIO
        # Resultado: dfs = {'Customers': DataFrame1, 'Products': DataFrame2, 'Sales': DataFrame3}
        dfs = pd.read_excel(uploaded_file, sheet_name=None)
        
        # EXPLICACIÓN TÉCNICA para la clase:
        # dfs NO es una lista/array, es un DICCIONARIO (como un objeto)
        # Clave = nombre de la hoja ('Customers', 'Products', 'Sales')
        # Valor = DataFrame con los datos de esa hoja
        
        # PASO 4: ITERAR SOBRE LAS HOJAS ESPERADAS
        # Buscamos específicamente estas 3 hojas que coinciden con nuestras tablas de BD
        for sheet_name in ['Customers', 'Products', 'Sales']:
            
            # PASO 5: VERIFICAR SI LA HOJA EXISTE
            # "sheet_name in dfs" pregunta: "¿existe esta clave en el diccionario?"
            # Como buscar una palabra en un diccionario físico
            if sheet_name in dfs:
                
                # PASO 6: EXTRAER EL DATAFRAME DE ESA HOJA
                # dfs[sheet_name] accede al valor usando la clave (nombre de hoja)
                # Es como dfs['Customers'] → obtiene el DataFrame de clientes
                df = dfs[sheet_name]
                
                # PASO 7: MOSTRAR INFORMACIÓN DE LA HOJA
                st.subheader(f"Hoja: {sheet_name}")
                
                # .columns.tolist() convierte los nombres de columnas en una lista
                # Ejemplo: ['customer_id', 'name', 'email']
                st.write("Columnas:", df.columns.tolist())
                
                # .head(10) muestra las primeras 10 filas del DataFrame
                # Como un "preview" de los datos antes de insertarlos
                st.dataframe(df.head(10))
                
                # PASO 8: BOTÓN PARA INSERTAR A LA BASE DE DATOS
                # key=sheet_name evita conflictos cuando hay múltiples botones
                # Sin key, Streamlit se confunde con botones del mismo nombre
                if st.button(f"Insertar datos de {sheet_name}", key=sheet_name):
                    
                    # PASO 9: PREPARAR NOMBRE DE TABLA
                    # .lower() convierte a minúsculas: 'Customers' → 'customers'
                    # Las tablas de PostgreSQL están en minúsculas
                    table_name = sheet_name.lower()
                    
                    # PASO 10: INSERTAR A LA BASE DE DATOS
                    try:
                        # df.to_sql() es la MAGIA que conecta pandas con SQL
                        # table_name: nombre de la tabla destino en la BD
                        # engine: conexión a PostgreSQL (SQLAlchemy)
                        # if_exists='append': agregar filas SIN borrar las existentes
                        # index=False: no incluir números de fila como columna
                        df.to_sql(table_name, engine, if_exists='append', index=False)
                        st.success(f"✅ Datos de {sheet_name} insertados exitosamente")
                        
                    except Exception as e:
                        # MANEJO DE ERRORES: Si algo sale mal, mostrar el error
                        # Errores comunes: columnas que no coinciden, tipos de datos incorrectos
                        st.error(f"❌ Error insertando {sheet_name}: {e}")

# -------------------------------------
# 7. Dashboard de Ventas - PRÁCTICA ADICIONAL
# -------------------------------------
# CLASE: Esta sección demuestra visualización de datos y consultas SQL avanzadas
# Conceptos: JOIN, SUM, GROUP BY, matplotlib, st.selectbox

elif menu == "Dashboard de Ventas":
    st.subheader("📊 Dashboard Interactivo")
    
    # SELECTOR DESPLEGABLE
    # st.selectbox crea una lista desplegable con opciones
    # El usuario puede elegir qué tipo de gráfico quiere ver
    chart_type = st.selectbox("Tipo de Gráfico", 
                             ["Ventas por Categoría", "Top 5 Productos", "Ventas por Mes"])
    
    if chart_type == "Ventas por Categoría":
        # CONSULTA SQL AVANZADA
        # JOIN: combina tablas sales y products
        # SUM(): suma las ventas por categoría
        # GROUP BY: agrupa resultados por categoría
        # CORRECCIÓN IMPORTANTE: p.price (no s.price) porque el precio está en products
        query = """
        SELECT p.category, SUM(s.quantity * p.price) as total_sales
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.category
        ORDER BY total_sales DESC;
        """
        df = fetch_query(query)
        
        # CREAR GRÁFICO CON MATPLOTLIB - EXPLICACIÓN DETALLADA
        # plt.subplots() devuelve DOS objetos:
        # fig = FIGURA (como el papel/lienzo donde dibujas)
        # ax = EJES (como el lápiz que dibuja EN el papel)
        #
        # ANALOGÍA: Imagina que estás dibujando:
        # fig = hoja de papel en blanco
        # ax = lápiz/marcador para dibujar EN esa hoja
        fig, ax = plt.subplots()
        
        # DIBUJAR EL GRÁFICO
        # ax.bar() usa el "lápiz" (ax) para dibujar barras EN el "papel" (fig)
        # x = categorías (eje horizontal), y = total de ventas (eje vertical)
        ax.bar(df['category'], df['total_sales'])
        
        # PERSONALIZAR EL GRÁFICO - USANDO ax (EL LÁPIZ)
        # Todos estos comandos usan ax.set_algo() porque estamos configurando los EJES
        ax.set_title('Ventas por Categoría')           # ax escribe el título
        ax.set_xlabel('Categoría')                     # ax etiqueta el eje X (horizontal)
        ax.set_ylabel('Ventas Totales')                # ax etiqueta el eje Y (vertical)
        plt.xticks(rotation=45)                        # Rotar texto del eje X 45 grados
        
        # MOSTRAR EL GRÁFICO COMPLETO EN STREAMLIT
        # st.pyplot(fig) toma toda la "hoja de papel" (fig) y la muestra en la web
        # NO usamos st.pyplot(ax) porque ax es solo el "lápiz", no el resultado final
        st.pyplot(fig)
        
        # MOSTRAR TABLA DE DATOS
        # Para que el usuario vea los números exactos además del gráfico
        st.dataframe(df)
    
    elif chart_type == "Top 5 Productos":
        # CONSULTA SQL PARA TOP 5 PRODUCTOS MÁS VENDIDOS
        # JOIN: combina tablas sales y products para obtener nombres de productos
        # SUM(): suma la cantidad total vendida de cada producto
        # GROUP BY: agrupa por producto específico
        # ORDER BY + LIMIT: ordena de mayor a menor y toma solo los 5 primeros
        query = """
        SELECT p.name, SUM(s.quantity) as total_quantity, 
               SUM(s.quantity * p.price) as total_revenue
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_quantity DESC
        LIMIT 5;
        """
        df = fetch_query(query)
        
        # CREAR GRÁFICO DE BARRAS HORIZONTALES
        # Usamos barh() para barras horizontales porque los nombres de productos pueden ser largos
        fig, ax = plt.subplots(figsize=(10, 6))  # figsize hace el gráfico más grande
        
        # ax.barh() crea barras horizontales (horizontal bars)
        # y = nombres de productos (eje vertical), x = cantidad vendida (eje horizontal)
        ax.barh(df['name'], df['total_quantity'])
        
        # PERSONALIZAR GRÁFICO HORIZONTAL
        ax.set_title('Top 5 Productos Más Vendidos')
        ax.set_xlabel('Cantidad Vendida')              # Eje X = cantidad
        ax.set_ylabel('Productos')                     # Eje Y = nombres
        
        # MOSTRAR GRÁFICO Y DATOS
        st.pyplot(fig)
        st.dataframe(df)
    
    elif chart_type == "Ventas por Mes":
        # CONSULTA SQL PARA VENTAS MENSUALES - EXPLICACIÓN DETALLADA DEL GROUP BY DOBLE
        
        # PASO 1: EXTRACT() saca partes de la fecha
        # EXTRACT(YEAR FROM '2024-03-15') = 2024
        # EXTRACT(MONTH FROM '2024-03-15') = 3
        
        # PASO 2: GROUP BY con DOS columnas crea COMBINACIONES únicas
        # Ejemplo de datos originales:
        # 2024-01-15, 2024-01-25, 2024-02-10, 2025-01-05
        #
        # GROUP BY year, month crea estos GRUPOS:
        # Grupo 1: year=2024 Y month=1 (enero 2024)
        # Grupo 2: year=2024 Y month=2 (febrero 2024)  
        # Grupo 3: year=2025 Y month=1 (enero 2025)
        #
        # Cada grupo suma sus ventas por separado
        
        query = """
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
        df = fetch_query(query)
        
        # CREAR COLUMNA DE FECHA LEGIBLE
        # Combinamos año y mes en formato "2024-01", "2024-02", etc.
        df['month_label'] = df['year'].astype(str) + '-' + df['month'].astype(str).str.zfill(2)
        
        # CREAR GRÁFICO DE LÍNEAS
        # plot() crea un gráfico de líneas, perfecto para mostrar tendencias en el tiempo
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # ax.plot() dibuja una línea conectando los puntos de ventas mensuales
        # marker='o' agrega círculos en cada punto de datos
        ax.plot(df['month_label'], df['monthly_sales'], marker='o', linewidth=2, markersize=6)
        
        # PERSONALIZAR GRÁFICO DE LÍNEAS
        ax.set_title('Evolución de Ventas por Mes')
        ax.set_xlabel('Mes')
        ax.set_ylabel('Ventas Totales ($)')
        plt.xticks(rotation=45)                        # Rotar fechas para que se lean mejor
        ax.grid(True, alpha=0.3)                       # Agregar cuadrícula suave
        
        # MOSTRAR GRÁFICO Y DATOS
        st.pyplot(fig)
        st.dataframe(df)
