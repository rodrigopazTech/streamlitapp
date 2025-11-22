# 🚀 App Educativa: Streamlit + PostgreSQL

## 📋 Descripción
Aplicación web educativa desarrollada con Streamlit y PostgreSQL para aprender conceptos de Python, bases de datos y desarrollo web.

## ✨ Características
- 🔍 **Vista previa de tablas** - Explora datos de PostgreSQL
- 💻 **Consultas SQL personalizadas** - Ejecuta tus propias consultas
- ➕ **CRUD Operations** - Crear, leer, actualizar y eliminar datos
- 📊 **Carga de Excel** - Importa datos desde archivos .xlsx
- 📈 **Dashboard de ventas** - Visualizaciones interactivas con matplotlib

## 🛠️ Tecnologías Utilizadas
- **Frontend**: Streamlit
- **Base de Datos**: PostgreSQL
- **Visualización**: Matplotlib
- **Análisis de Datos**: Pandas
- **Archivos Excel**: OpenPyXL

## 🎯 Conceptos de Python Cubiertos
- Importación de librerías
- Funciones y parámetros
- Manejo de excepciones (try-except-finally)
- Estructuras de control (if-elif-else)
- Manipulación de DataFrames con Pandas
- Trabajo con diccionarios
- Conexiones a bases de datos
- Visualización de datos
- Procesamiento de archivos

## 📚 Para Estudiantes
Esta aplicación es ideal para aprender:
1. **Python básico e intermedio**
2. **Conexiones a bases de datos**
3. **Desarrollo de aplicaciones web**
4. **Análisis y visualización de datos**
5. **Operaciones CRUD en SQL**

## 🌐 Demo en Vivo
[Ver aplicación desplegada](https://tu-app.streamlit.app)

## 🚀 Cómo usar localmente

### Opción 1: Con Docker (Recomendado)
```bash
# Clonar el repositorio
git clone [URL_DEL_REPO]
cd my_project_stack

# Ejecutar con Docker Compose
docker-compose up -d

# Acceder a la aplicación
open http://localhost:8501
```

### Opción 2: Instalación manual
```bash
# Instalar dependencias
pip install -r streamlit_app/requirements.txt

# Configurar base de datos PostgreSQL
# (Requiere PostgreSQL instalado localmente)

# Ejecutar la aplicación
cd streamlit_app
streamlit run app.py
```

## 📊 Estructura del Proyecto
```
my_project_stack/
├── streamlit_app/
│   ├── app.py              # Aplicación principal
│   ├── requirements.txt    # Dependencias Python
│   └── Dockerfile         # Configuración Docker
├── docker-compose.yml     # Orquestación de servicios
└── README.md             # Este archivo
```

## 🎓 Ejercicios Sugeridos para Estudiantes

### Nivel Principiante
1. Modifica los colores y títulos de la interfaz
2. Agrega una nueva tabla simple (ej: "estudiantes")
3. Crea consultas SQL básicas (SELECT con WHERE)

### Nivel Intermedio
4. Implementa validación de datos antes de insertar
5. Agrega más tipos de gráficos (pie charts, histogramas)
6. Crea filtros dinámicos por fecha

### Nivel Avanzado
7. Implementa autenticación de usuarios
8. Agrega exportación de reportes en PDF
9. Crea API endpoints con FastAPI

## 🤝 Contribuciones
¡Las contribuciones son bienvenidas! Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto
- **Instructor**: [Tu nombre]
- **Email**: [tu.email@ejemplo.com]
- **Curso**: Python para Análisis de Datos

## 📝 Licencia
Este proyecto está bajo la licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

---
*Desarrollado con ❤️ para el aprendizaje de Python y desarrollo web*