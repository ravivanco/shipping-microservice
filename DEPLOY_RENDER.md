# 🚀 Guía de Despliegue en Render

Esta guía te llevará paso a paso para desplegar tu microservicio en Render.

## 📋 Prerrequisitos

1. ✅ Cuenta en GitHub (crear una si no tenés)
2. ✅ Cuenta en Render (gratis en https://render.com)
3. ✅ Git instalado en tu computadora

## 🔧 Paso 1: Preparar Git y GitHub

### 1.1 Inicializar Git en el proyecto

Abrí PowerShell en la carpeta del proyecto y ejecutá:

```powershell
cd "C:\Users\USUARIO\Downloads\Entorno Cloud\shipping-microservice"

# Inicializar Git
git init

# Agregar todos los archivos
git add .

# Hacer el primer commit
git commit -m "Initial commit: Shipping Microservice con Arquitectura Limpia y DDD"
```

### 1.2 Crear repositorio en GitHub

1. Ve a https://github.com
2. Click en el botón "+" arriba a la derecha → "New repository"
3. Configuración:
   - **Repository name**: `shipping-microservice`
   - **Description**: `Microservicio de Gestión de Envíos con Arquitectura Limpia y DDD`
   - **Visibility**: Public (para usar el plan gratuito de Render)
   - NO marques "Initialize with README" (ya tenemos archivos)
4. Click en "Create repository"

### 1.3 Conectar con GitHub

Copiá los comandos que aparecen en GitHub (sección "…or push an existing repository"):

```powershell
# Agregar remote (reemplazá con tu usuario de GitHub)
git remote add origin https://github.com/TU-USUARIO/shipping-microservice.git

# Renombrar rama a main (si es necesario)
git branch -M main

# Subir el código
git push -u origin main
```

Si te pide credenciales, usá tu usuario de GitHub y un **Personal Access Token** (no la contraseña):
- Crear token en: Settings → Developer settings → Personal access tokens → Tokens (classic)
- Permisos necesarios: `repo` (todos los checkboxes)

## 🌐 Paso 2: Desplegar en Render

### 2.1 Crear cuenta en Render

1. Ve a https://render.com
2. Click en "Get Started"
3. Registrate con GitHub (recomendado) o email

### 2.2 Conectar GitHub

1. Render te pedirá conectar con GitHub
2. Click en "Connect GitHub"
3. Autorizá a Render para acceder a tus repositorios

### 2.3 Crear Web Service

1. En el dashboard de Render, click en "New +" (botón azul arriba a la derecha)
2. Selecciona "Web Service"
3. Te mostrará tus repositorios de GitHub:
   - Si no aparece, click en "Configure account" y da permisos
   - Buscá `shipping-microservice`
   - Click en "Connect"

### 2.4 Configurar el servicio

**Configuración básica:**

| Campo | Valor |
|-------|-------|
| **Name** | `shipping-microservice` (o el nombre que prefieras) |
| **Region** | Frankfurt (EU Central) - más cercano a España |
| **Branch** | `main` |
| **Root Directory** | (dejar vacío) |
| **Environment** | **Docker** ⚠️ MUY IMPORTANTE |
| **Instance Type** | Free |

**NO necesitás configurar:**
- Build Command (Docker lo maneja automáticamente)
- Start Command (está en el Dockerfile)

### 2.5 Variables de Entorno (Opcional)

Por defecto no necesitás agregar ninguna, pero podés agregar estas si querés:

| Key | Value |
|-----|-------|
| `PORT` | `5000` |
| `PYTHONUNBUFFERED` | `1` |

Para agregarlas:
1. Hacé scroll hasta "Environment Variables"
2. Click en "Add Environment Variable"

### 2.6 Iniciar despliegue

1. Hacé scroll hasta abajo
2. Click en "Create Web Service" (botón azul grande)
3. ☕ **Render comenzará a desplegar** - Esto toma 5-10 minutos la primera vez

### 2.7 Monitorear el despliegue

Verás los logs en tiempo real:
- ✅ Líneas verdes = éxito
- ❌ Líneas rojas = errores
- Buscá el mensaje: `==> Your service is live 🎉`

## ✅ Paso 3: Probar el servicio

### 3.1 Obtener la URL

Una vez desplegado, en la parte superior verás la URL:
```
https://shipping-microservice-XXXX.onrender.com
```

### 3.2 Probar el Health Check

Abrí PowerShell y ejecutá:

```powershell
# Reemplazá con tu URL real
$url = "https://shipping-microservice-XXXX.onrender.com"

# Probar health check
Invoke-RestMethod "$url/health"
```

Deberías ver:
```json
{
  "status": "healthy",
  "service": "shipping-microservice",
  "repository_count": 0
}
```

### 3.3 Crear un envío de prueba

```powershell
$body = @{
  pedido_id = "PED-TEST-001"
  origen = @{
    calle = "Gran Vía"
    numero = "100"
    ciudad = "Madrid"
    codigo_postal = "28013"
    provincia = "Madrid"
    pais = "España"
  }
  destino = @{
    calle = "Rambla Catalunya"
    numero = "50"
    ciudad = "Barcelona"
    codigo_postal = "08007"
    provincia = "Barcelona"
    pais = "España"
  }
  destinatario = @{
    nombre = "María García"
    telefono = "+34622334455"
  }
  peso_kg = 2.5
  tipo_envio = "express"
} | ConvertTo-Json

Invoke-RestMethod -Uri "$url/api/envios/" -Method POST -Body $body -ContentType "application/json"
```

## 📮 Paso 4: Usar Postman con Render

### 4.1 Importar colección

1. Abrí Postman
2. Click en "Import"
3. Arrastrá el archivo `postman_collection.json`
4. Click en "Import"

### 4.2 Configurar variables

1. En la colección "Shipping Microservice", click en los 3 puntos
2. Seleccioná "Edit"
3. Ve a la pestaña "Variables"
4. Cambiá `base_url`:
   - **Initial Value**: Tu URL de Render
   - **Current Value**: Tu URL de Render
   - Ejemplo: `https://shipping-microservice-xxxx.onrender.com`
5. Click en "Save"

### 4.3 Probar los endpoints

Ejecutá los requests en orden:
1. Health Check
2. Crear Envío Express (esto guardará automáticamente el `envio_id`)
3. Asignar Transportista
4. Actualizar a En Preparación
5. Actualizar a En Tránsito
6. Consultar Seguimiento por Código

## 🔄 Paso 5: Actualizar el servicio

Cuando hagas cambios en tu código:

```powershell
# Agregar cambios
git add .

# Commit
git commit -m "Descripción de los cambios"

# Push a GitHub
git push

# Render detectará automáticamente los cambios y redespleará 🚀
```

## ⚡ Notas Importantes sobre el Plan Free

1. **Sleep automático**: Después de 15 minutos sin actividad, el servicio entra en "sleep"
   - Primera petición después de sleep tarda ~30-60 segundos
   - Para mantenerlo activo, usá un servicio de "ping" cada 10 minutos

2. **Límites del plan Free**:
   - 750 horas/mes (suficiente para 1 servicio 24/7)
   - 512 MB RAM
   - Build time: ilimitado

3. **Keep-alive automático** (opcional):
   Podés usar servicios como UptimeRobot o Better Uptime para hacer ping cada 10 minutos:
   ```
   GET https://tu-servicio.onrender.com/health
   ```

## 🐛 Troubleshooting

### Error: "Deploy failed"
1. Revisá los logs en Render
2. Verificá que el Dockerfile esté correcto
3. Asegurate que `requirements.txt` tenga todas las dependencias

### Error: "Repository not found"
1. Verificá que el repo sea público
2. Reconectá GitHub en Render settings

### Error: "Port already in use"
- Render maneja esto automáticamente, no deberías ver este error

### El servicio está muy lento
- Primera petición después de sleep es lenta (plan Free)
- Considerá usar un "ping" cada 10 minutos

## 📞 Soporte

- Documentación Render: https://render.com/docs
- GitHub del proyecto: https://github.com/TU-USUARIO/shipping-microservice
- Documentación de la API: Ver archivo README.md

---

## 🎉 ¡Listo!

Tu microservicio está desplegado y funcionando en producción con:
- ✅ Arquitectura Limpia
- ✅ Domain-Driven Design
- ✅ Docker
- ✅ API REST completa
- ✅ Disponible 24/7
- ✅ HTTPS automático
- ✅ Logs en tiempo real
- ✅ Auto-deploy con cada push a GitHub
