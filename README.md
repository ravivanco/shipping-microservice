# 🚚 Microservicio de Gestión de Envíos

Microservicio para e-commerce implementando **Arquitectura Limpia** y **Domain-Driven Design (DDD)** con Flask.

## 📋 Características

- ✅ **Arquitectura Limpia** con 4 capas bien definidas
- ✅ **DDD**: Agregados, Entidades, Value Objects, Repositorios
- ✅ **API REST** completa con Flask
- ✅ **Repositorio en memoria** (fácilmente reemplazable)
- ✅ **Comunicación flexible** con otros contextos (REST/Message Queue)
- ✅ **Dockerizado** y listo para producción
- ✅ **Documentación Postman** incluida

## 🏗️ Arquitectura

```
shipping-microservice/
├── src/
│   ├── domain/              # Capa de Dominio (DDD)
│   │   ├── value_objects.py # Value Objects inmutables
│   │   ├── entities.py      # Entidades con identidad
│   │   ├── aggregates.py    # Agregado Envio (raíz)
│   │   ├── repositories.py  # Interfaces de repositorio
│   │   └── exceptions.py    # Excepciones del dominio
│   │
│   ├── application/         # Capa de Aplicación
│   │   ├── dtos.py          # Data Transfer Objects
│   │   ├── crear_envio_usecase.py
│   │   ├── consultar_seguimiento_usecase.py
│   │   ├── actualizar_estado_usecase.py
│   │   ├── asignar_transportista_usecase.py
│   │   └── listar_envios_usecase.py
│   │
│   ├── infrastructure/      # Capa de Infraestructura
│   │   ├── persistence/
│   │   │   └── in_memory_repository.py
│   │   └── adapters/
│   │       ├── pedidos_adapter.py
│   │       └── transportistas_adapter.py
│   │
│   └── presentation/        # Capa de Presentación
│       ├── app.py           # Aplicación Flask
│       └── controllers/
│           └── envios_controller.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🚀 Ejecución Local

### Opción 1: Python directo

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la aplicación
python -m src.presentation.app

# El servicio estará en http://localhost:5000
```

### Opción 2: Docker Compose (Recomendado)

```bash
# Construir y ejecutar
docker-compose up --build

# Ejecutar en background
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener
docker-compose down
```

### Opción 3: Docker manual

```bash
# Construir imagen
docker build -t shipping-microservice .

# Ejecutar contenedor
docker run -p 5000:5000 shipping-microservice
```

## 📡 API Endpoints

### 1. Health Check
```http
GET /health
```

### 2. Crear Envío
```http
POST /api/envios/
Content-Type: application/json

{
  "pedido_id": "PED-001",
  "origen": {
    "calle": "Av. Principal",
    "numero": "123",
    "ciudad": "Madrid",
    "codigo_postal": "28001",
    "provincia": "Madrid",
    "pais": "España"
  },
  "destino": {
    "calle": "Calle Secundaria",
    "numero": "456",
    "ciudad": "Barcelona",
    "codigo_postal": "08001",
    "provincia": "Barcelona",
    "pais": "España",
    "referencia": "Edificio azul"
  },
  "destinatario": {
    "nombre": "Juan Pérez",
    "telefono": "+34666777888",
    "email": "juan@example.com"
  },
  "peso_kg": 5.5,
  "alto_cm": 30,
  "ancho_cm": 25,
  "largo_cm": 40,
  "tipo_envio": "express",
  "observaciones": "Frágil",
  "requiere_firma": true
}
```

### 3. Listar Envíos
```http
GET /api/envios/
GET /api/envios/?estado=en_transito
GET /api/envios/?pedido_id=PED-001
GET /api/envios/?transportista_id=TRANS-001
```

### 4. Obtener Envío por ID
```http
GET /api/envios/{envio_id}
```

### 5. Consultar Seguimiento
```http
GET /api/envios/seguimiento/{codigo_seguimiento}
```

### 6. Actualizar Estado
```http
PUT /api/envios/{envio_id}/estado
Content-Type: application/json

{
  "estado": "en_transito",
  "ubicacion": "Barcelona Centro",
  "descripcion": "En ruta hacia destino"
}
```

### 7. Asignar Transportista
```http
POST /api/envios/{envio_id}/transportista
Content-Type: application/json

{
  "transportista_id": "TRANS-001",
  "transportista_nombre": "Juan Pérez",
  "transportista_telefono": "+34666777888",
  "transportista_vehiculo": "Furgoneta"
}
```

## 🎯 Estados del Envío

- `pendiente` - Envío creado, esperando procesamiento
- `en_preparacion` - Envío siendo preparado en almacén
- `en_transito` - Envío recogido y en camino
- `en_reparto` - Envío en la última milla
- `entregado` - Envío entregado exitosamente
- `devuelto` - Envío devuelto al origen
- `cancelado` - Envío cancelado

## 🎨 Tipos de Envío

- `estandar` - Entrega en 5 días
- `express` - Entrega en 2 días
- `prioritario` - Entrega en 1 día

## 🐳 Despliegue en Render

### Paso 1: Preparar el repositorio
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <tu-repositorio>
git push -u origin main
```

### Paso 2: Crear Web Service en Render
1. Ve a https://render.com y crea una cuenta
2. Click en "New +" → "Web Service"
3. Conecta tu repositorio de GitHub
4. Configuración:
   - **Name**: shipping-microservice
   - **Environment**: Docker
   - **Region**: Frankfurt (EU Central)
   - **Branch**: main
   - **Plan**: Free

### Paso 3: Variables de Entorno (Opcional)
```
PORT=5000
PYTHONUNBUFFERED=1
```

### Paso 4: Deploy
- Click en "Create Web Service"
- Render automáticamente detectará el Dockerfile
- Esperá 5-10 minutos para el primer despliegue

### Paso 5: Probar el servicio
```bash
# Obtener la URL de Render (ej: https://shipping-microservice.onrender.com)
curl https://tu-servicio.onrender.com/health
```

## 📮 Colección Postman

Importá el archivo `postman_collection.json` en Postman para probar todos los endpoints.

**Variable a configurar:**
- `base_url`: `http://localhost:5000` (local) o `https://tu-servicio.onrender.com` (producción)

## 🧪 Ejemplos de Uso

### Ejemplo completo: Crear y trackear un envío

```bash
# 1. Crear envío
curl -X POST http://localhost:5000/api/envios/ \
  -H "Content-Type: application/json" \
  -d '{
    "pedido_id": "PED-12345",
    "origen": {
      "calle": "Gran Vía",
      "numero": "100",
      "ciudad": "Madrid",
      "codigo_postal": "28013",
      "provincia": "Madrid",
      "pais": "España"
    },
    "destino": {
      "calle": "Rambla Catalunya",
      "numero": "50",
      "ciudad": "Barcelona",
      "codigo_postal": "08007",
      "provincia": "Barcelona",
      "pais": "España"
    },
    "destinatario": {
      "nombre": "María García",
      "telefono": "+34622334455"
    },
    "peso_kg": 2.5,
    "tipo_envio": "express"
  }'

# Respuesta incluye: envio_id y codigo_seguimiento

# 2. Asignar transportista
curl -X POST http://localhost:5000/api/envios/{envio_id}/transportista \
  -H "Content-Type: application/json" \
  -d '{
    "transportista_id": "TRANS-001",
    "transportista_nombre": "Carlos López"
  }'

# 3. Actualizar a "en preparación"
curl -X PUT http://localhost:5000/api/envios/{envio_id}/estado \
  -H "Content-Type: application/json" \
  -d '{"estado": "en_preparacion"}'

# 4. Actualizar a "en tránsito"
curl -X PUT http://localhost:5000/api/envios/{envio_id}/estado \
  -H "Content-Type: application/json" \
  -d '{"estado": "en_transito"}'

# 5. Consultar seguimiento
curl http://localhost:5000/api/envios/seguimiento/{codigo_seguimiento}
```

## 🔌 Integración con Otros Contextos

El microservicio está diseñado para comunicarse con:

### Contexto de Pedidos
- Notifica cuando se crea un envío
- Notifica cambios de estado
- Consulta información del pedido

### Contexto de Transportistas
- Solicita asignación de transportista
- Notifica cuando el envío está listo
- Consulta disponibilidad

**Implementaciones disponibles:**
- REST API (productivo)
- Mock Adapter (desarrollo/testing)

## 🛠️ Tecnologías Utilizadas

- **Python 3.11**
- **Flask 3.0** - Framework web
- **Gunicorn** - WSGI server para producción
- **Docker** - Containerización
- **DDD** - Domain-Driven Design
- **Clean Architecture** - Arquitectura en capas

## 📝 Licencia

MIT License

## 👨‍💻 Autor

Desarrollado con Arquitectura Limpia y DDD
