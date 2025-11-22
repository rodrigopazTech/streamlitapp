#!/bin/bash

# 🚀 Script de Inicialización para Estudiantes
# Este script ayuda a preparar el proyecto para GitHub y deployment

echo "🚀 Configurando proyecto para deployment..."

# Verificar que estamos en el directorio correcto
if [ ! -f "app.py" ]; then
    echo "❌ Error: No se encontró app.py"
    echo "   Ejecuta este script desde el directorio del proyecto"
    exit 1
fi

# Inicializar git si no existe
if [ ! -d ".git" ]; then
    echo "📦 Inicializando repositorio git..."
    git init
    git branch -M main
else
    echo "✅ Repositorio git ya existe"
fi

# Verificar archivos necesarios
echo "🔍 Verificando archivos necesarios..."

files=(
    "requirements.txt"
    "README.md" 
    ".gitignore"
    ".streamlit/config.toml"
    ".streamlit/secrets.toml.example"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ $file (faltante)"
    fi
done

# Agregar archivos a git
echo "📝 Agregando archivos a git..."
git add .

# Verificar status
echo "📊 Status del repositorio:"
git status

echo ""
echo "🎯 Próximos pasos:"
echo "1. git commit -m 'Initial commit: Streamlit PostgreSQL app'"
echo "2. Crear repositorio en GitHub"
echo "3. git remote add origin https://github.com/tu-usuario/tu-repo.git"
echo "4. git push -u origin main"
echo "5. Seguir la guía en DEPLOYMENT_GUIDE.md"
echo ""
echo "📚 Para deployment, consulta: DEPLOYMENT_GUIDE.md"
echo "🎉 ¡Tu proyecto está listo para GitHub!"