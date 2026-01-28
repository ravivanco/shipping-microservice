# 🎯 PRÓXIMOS PASOS - Guía Rápida

Esta guía te indica los pasos exactos para levantar y probar tu microservicio.

## ✅ Paso 1: Probar Localmente con Python

### 1.1 Instalar dependencias

Abrí PowerShell en esta carpeta y ejecutá:

```powershell
pip install -r requirements.txt
```

### 1.2 Ejecutar el microservicio

**Opción A - Script automático:**
```powershell
.\run.ps1
```

**Opción B - Manual:**
```powershell
python -m src.presentation.app
```

El servicio estará corriendo en: http://localhost:5000

### 1.3 Probar los endpoints

**Opción A - Script de pruebas automático:**
Abrí otra terminal PowerShell y ejecutá:
```powershell
.\test_local.ps1
```

**Opción B - Prueba manual con curl:**
```powershell
# Health Check
Invoke-RestMethod http://localhost:5000/health
```

---

## 🐳 Paso 2: Ejecutar con Docker

### 2.1 Construir la imagen Docker

```powershell
docker build -t shipping-microservice .
```

### 2.2 Ejecutar el contenedor

```powershell
docker run -p 5000:5000 shipping-microservice
```

**O usar Docker Compose (más fácil):**

```powershell
# Iniciar
docker-compose up

# Iniciar en background
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener
docker-compose down
```

### 2.3 Verificar que funciona

```powershell
Invoke-RestMethod http://localhost:5000/health
```

---

## 📮 Paso 3: Probar con Postman

### 3.1 Importar la colección

1. Abrí Postman
2. Click en **Import**
3. Seleccioná el archivo `postman_collection.json`
4. Click en **Import**

### 3.2 Configurar la variable base_url

1. Click en la colección "Shipping Microservice"
2. Ve a la pestaña **Variables**
3. En `base_url`, poné: `http://localhost:5000`
4. Click en **Save**

### 3.3 Ejecutar las peticiones

Probá los endpoints en este orden:
1. **1. Health Check** - Verificar que el servicio está corriendo
2. **2. Crear Envío Express** - Crea un envío y guarda automáticamente el ID
3. **4. Listar Todos los Envíos** - Ver todos los envíos
4. **7. Obtener Envío por ID** - Ver detalles del envío creado
5. **9. Asignar Transportista** - Asignar un transportista
6. **10. Actualizar a En Preparación** - Cambiar estado
7. **11. Actualizar a En Tránsito** - Cambiar estado
8. **8. Consultar Seguimiento por Código** - Ver el historial completo

---

## 🚀 Paso 4: Desplegar en Render (Cloud)

### 4.1 Prerequisitos

- Cuenta en GitHub: https://github.com
- Cuenta en Render: https://render.com (gratis)

### 4.2 Subir a GitHub

```powershell
# Inicializar Git
git init

# Agregar archivos
git add .

# Commit
git commit -m "Initial commit: Shipping Microservice"

# Conectar con GitHub (reemplazá TU-USUARIO)
git remote add origin https://github.com/TU-USUARIO/shipping-microservice.git
git branch -M main
git push -u origin main
```

### 4.3 Desplegar en Render

**Seguí la guía detallada en:** [`DEPLOY_RENDER.md`](DEPLOY_RENDER.md)

Resumen rápido:
1. Ve a https://render.com
2. Click en **New +** → **Web Service**
3. Conectá tu repositorio de GitHub
4. Configuración:
   - **Environment**: Docker ⚠️ IMPORTANTE
   - **Region**: Frankfurt (EU Central)
   - **Instance Type**: Free
5. Click en **Create Web Service**
6. Esperá 5-10 minutos

### 4.4 Probar en producción

Una vez desplegado, usá la URL de Render:

```powershell
$url = "https://tu-servicio.onrender.com"
Invoke-RestMethod "$url/health"
```

---

## 📊 Resumen de Comandos Útiles

### Local con Python
```powershell
# Ejecutar
python -m src.presentation.app

# Probar
.\test_local.ps1
```

### Local con Docker
```powershell
# Con docker-compose (recomendado)
docker-compose up
docker-compose down

# O manual
docker build -t shipping-microservice .
docker run -p 5000:5000 shipping-microservice
```

### Probar endpoints
```powershell
# Health check
Invoke-RestMethod http://localhost:5000/health

# Crear envío (ver test_local.ps1 para el JSON completo)
Invoke-RestMethod -Uri "http://localhost:5000/api/envios/" -Method POST -Body $json -ContentType "application/json"

# Listar envíos
Invoke-RestMethod http://localhost:5000/api/envios/
```

---

## 🎯 Estructura del Proyecto

```
shipping-microservice/
├── src/
│   ├── domain/              # 🏛️ Lógica de negocio pura
│   │   ├── value_objects.py # Objetos valor
│   │   ├── entities.py      # Entidades
│   │   ├── aggregates.py    # Agregado Envio
│   │   ├── repositories.py  # Interfaces
│   │   └── exceptions.py    # Excepciones
│   ├── application/         # 🎯 Casos de uso
│   ├── infrastructure/      # 🔧 Implementaciones técnicas
│   └── presentation/        # 🌐 API REST Flask
├── Dockerfile              # 🐳 Configuración Docker
├── docker-compose.yml      # 🐳 Orquestación
├── requirements.txt        # 📦 Dependencias Python
├── postman_collection.json # 📮 Colección Postman
├── run.ps1                # ▶️ Script de ejecución
├── test_local.ps1         # 🧪 Script de pruebas
├── README.md              # 📖 Documentación principal
└── DEPLOY_RENDER.md       # 🚀 Guía de despliegue
```

---

## ❓ Problemas Comunes

### Error: "pip no encontrado"
```powershell
# Instalar Python desde python.org
# O usar:
python -m pip install -r requirements.txt
```

### Error: "puerto 5000 en uso"
```powershell
# Cambiar puerto
$env:PORT=5001
python -m src.presentation.app
```

### Error: "módulo Flask no encontrado"
```powershell
pip install -r requirements.txt
```

### Docker: "Cannot connect to Docker daemon"
- Asegurate de que Docker Desktop está corriendo
- En Windows: Buscá "Docker Desktop" y ejecutalo

---

## 📚 Documentación Adicional

- **API completa**: Ver [`README.md`](README.md)
- **Despliegue en Render**: Ver [`DEPLOY_RENDER.md`](DEPLOY_RENDER.md)
- **Colección Postman**: Importar [`postman_collection.json`](postman_collection.json)

---

## 🎉 ¡Empezá Ahora!

1. Ejecutá: `.\run.ps1`
2. Abrí otra terminal: `.\test_local.ps1`
3. Importá la colección en Postman
4. Probá los endpoints
5. Desplegá en Render cuando estés listo

**¡Tu microservicio con Arquitectura Limpia y DDD está listo! 🚀**
