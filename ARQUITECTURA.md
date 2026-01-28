# 🏗️ Arquitectura del Microservicio

## Diagrama de Capas (Clean Architecture)

```
┌─────────────────────────────────────────────────────────────────┐
│                     CAPA DE PRESENTACIÓN                        │
│  (Flask API REST - Controllers - Routes - JSON Serialization)  │
│                                                                 │
│  • envios_controller.py   → POST /api/envios/                  │
│  • app.py                 → GET /api/envios/{id}               │
│                           → PUT /api/envios/{id}/estado        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ DTOs (Data Transfer Objects)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CAPA DE APLICACIÓN                          │
│           (Casos de Uso - Orquestación - Lógica de app)        │
│                                                                 │
│  • CrearEnvioUseCase                                           │
│  • ConsultarSeguimientoUseCase                                 │
│  • ActualizarEstadoUseCase                                     │
│  • AsignarTransportistaUseCase                                 │
│  • ListarEnviosUseCase                                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Interfaces (Dependency Inversion)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CAPA DE DOMINIO (DDD)                       │
│         (Lógica de Negocio Pura - Reglas del negocio)          │
│                                                                 │
│  AGREGADO RAÍZ:                                                │
│  • Envio                  → Lógica de estados                  │
│                           → Cálculo de costos                  │
│                           → Validaciones de negocio            │
│                                                                 │
│  VALUE OBJECTS:                                                │
│  • Direccion              → EstadoEnvio                        │
│  • Dimensiones            → TipoEnvio                          │
│  • DatosDestinatario      → CodigoSeguimiento                  │
│  • InformacionPedido                                           │
│                                                                 │
│  ENTIDADES:                                                    │
│  • EventoSeguimiento      → Historial del envío                │
│  • Transportista          → Datos del transportista            │
│                                                                 │
│  INTERFACES:                                                   │
│  • IEnvioRepository       → Contrato del repositorio           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Implementaciones
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  CAPA DE INFRAESTRUCTURA                        │
│       (Detalles técnicos - Persistencia - Comunicación)        │
│                                                                 │
│  PERSISTENCIA:                                                 │
│  • InMemoryEnvioRepository → Repositorio en memoria            │
│                                                                 │
│  ADAPTADORES EXTERNOS:                                         │
│  • PedidosAdapter         → Comunicación con contexto Pedidos  │
│  • TransportistasAdapter  → Comunicación con Transportistas    │
│                           → REST API o Message Queue           │
└─────────────────────────────────────────────────────────────────┘
```

## Flujo de Datos (Ejemplo: Crear Envío)

```
Cliente (Postman/Browser)
    │
    │ POST /api/envios/
    │ { pedido_id, origen, destino, ... }
    ▼
┌──────────────────────────────────────┐
│  PRESENTATION LAYER                  │
│  envios_controller.py                │
│  ├─ Recibe request HTTP              │
│  ├─ Valida JSON                      │
│  └─ Crea CrearEnvioDTO               │
└───────────┬──────────────────────────┘
            │
            │ CrearEnvioDTO
            ▼
┌──────────────────────────────────────┐
│  APPLICATION LAYER                   │
│  CrearEnvioUseCase                   │
│  ├─ Valida datos                     │
│  ├─ Crea Value Objects               │
│  ├─ Genera código seguimiento        │
│  ├─ Crea agregado Envio              │
│  └─ Llama al repositorio             │
└───────────┬──────────────────────────┘
            │
            │ Envio (agregado)
            ▼
┌──────────────────────────────────────┐
│  DOMAIN LAYER                        │
│  Agregado Envio                      │
│  ├─ Aplica reglas de negocio         │
│  ├─ Valida estado inicial            │
│  ├─ Registra evento inicial          │
│  └─ Retorna entidad válida           │
└───────────┬──────────────────────────┘
            │
            │ save(envio)
            ▼
┌──────────────────────────────────────┐
│  INFRASTRUCTURE LAYER                │
│  InMemoryEnvioRepository             │
│  ├─ Persiste en memoria              │
│  └─ Retorna envio guardado           │
└───────────┬──────────────────────────┘
            │
            │ EnvioResponseDTO
            ▼
Cliente recibe:
{
  "success": true,
  "data": {
    "envio_id": "...",
    "codigo_seguimiento": "ENV-XXXX",
    "estado": "pendiente",
    ...
  }
}
```

## Principios de DDD Aplicados

### 1. **Agregado Raíz: Envio**
- Controla el ciclo de vida completo
- Garantiza invariantes del dominio
- Único punto de acceso para modificaciones

### 2. **Value Objects (Inmutables)**
- `Direccion`: Encapsula lógica de direcciones
- `Dimensiones`: Valida y calcula volumen
- `CodigoSeguimiento`: Garantiza formato único
- `EstadoEnvio` y `TipoEnvio`: Enumeraciones tipo-seguras

### 3. **Entidades con Identidad**
- `EventoSeguimiento`: Historial del envío
- `Transportista`: Información del transportista

### 4. **Bounded Context**
```
┌──────────────────┐      API REST      ┌──────────────────┐
│  CONTEXTO        │◄──────────────────►│  CONTEXTO        │
│  PEDIDOS         │   o Message Queue  │  ENVÍOS          │
└──────────────────┘                    └──────────────────┘
                                               ▲
                                               │
                                               │
                                               ▼
                                        ┌──────────────────┐
                                        │  CONTEXTO        │
                                        │  TRANSPORTISTAS  │
                                        └──────────────────┘
```

### 5. **Repository Pattern**
- Interfaz en el dominio (`IEnvioRepository`)
- Implementación en infraestructura
- Fácil cambio a base de datos real

## Estados del Envío (Máquina de Estados)

```
      ┌─────────────┐
      │  PENDIENTE  │
      └──────┬──────┘
             │
             │ iniciar_preparacion()
             ▼
      ┌──────────────────┐
      │  EN_PREPARACION  │
      └──────┬───────────┘
             │
             │ iniciar_transito()
             ▼
      ┌──────────────┐
      │  EN_TRANSITO │
      └──────┬───────┘
             │
             │ marcar_en_reparto()
             ▼
      ┌──────────────┐
      │  EN_REPARTO  │
      └──────┬───────┘
             │
             ├─► marcar_entregado() ──► ENTREGADO ✅
             ├─► marcar_devuelto()  ──► DEVUELTO
             └─► cancelar_envio()   ──► CANCELADO
```

## Ventajas de esta Arquitectura

### ✅ Testeable
- Cada capa puede probarse independientemente
- Mocks fáciles de implementar
- Lógica de negocio aislada

### ✅ Mantenible
- Separación clara de responsabilidades
- Cambios localizados en una capa
- Fácil de entender y navegar

### ✅ Escalable
- Fácil cambiar de repositorio en memoria a DB
- Fácil agregar nuevos casos de uso
- Fácil cambiar comunicación REST a colas

### ✅ Independiente de Frameworks
- El dominio no conoce Flask
- El dominio no conoce HTTP
- Lógica de negocio pura en Python

## Tecnologías Utilizadas

```
┌─────────────────────────────────────────┐
│  PRESENTACIÓN                           │
│  • Flask 3.0         (Web framework)    │
│  • Flask-CORS        (CORS support)     │
│  • Gunicorn          (WSGI server)      │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│  APLICACIÓN                             │
│  • Python 3.11       (Language)         │
│  • Dataclasses       (DTOs)             │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│  DOMINIO                                │
│  • Python puro       (No dependencies)  │
│  • Enum              (Value Objects)    │
│  • ABC               (Interfaces)       │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│  INFRAESTRUCTURA                        │
│  • Dict              (In-memory DB)     │
│  • Requests          (HTTP client)      │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│  DEPLOYMENT                             │
│  • Docker            (Containerization) │
│  • Render            (Cloud hosting)    │
└─────────────────────────────────────────┘
```

## Estructura de Archivos Completa

```
shipping-microservice/
│
├── src/                          # Código fuente
│   ├── domain/                   # 🏛️ CAPA DE DOMINIO (DDD)
│   │   ├── __init__.py
│   │   ├── value_objects.py      # Value Objects inmutables
│   │   ├── entities.py           # Entidades con identidad
│   │   ├── aggregates.py         # Agregado Envio (raíz)
│   │   ├── repositories.py       # Interfaces
│   │   └── exceptions.py         # Excepciones del dominio
│   │
│   ├── application/              # 🎯 CAPA DE APLICACIÓN
│   │   ├── __init__.py
│   │   ├── dtos.py               # Data Transfer Objects
│   │   ├── crear_envio_usecase.py
│   │   ├── consultar_seguimiento_usecase.py
│   │   ├── actualizar_estado_usecase.py
│   │   ├── asignar_transportista_usecase.py
│   │   └── listar_envios_usecase.py
│   │
│   ├── infrastructure/           # 🔧 CAPA DE INFRAESTRUCTURA
│   │   ├── __init__.py
│   │   ├── persistence/
│   │   │   ├── __init__.py
│   │   │   └── in_memory_repository.py
│   │   └── adapters/
│   │       ├── __init__.py
│   │       ├── interfaces.py
│   │       ├── pedidos_adapter.py
│   │       └── transportistas_adapter.py
│   │
│   └── presentation/             # 🌐 CAPA DE PRESENTACIÓN
│       ├── __init__.py
│       ├── app.py                # Aplicación Flask
│       └── controllers/
│           ├── __init__.py
│           └── envios_controller.py
│
├── Dockerfile                    # Configuración Docker
├── docker-compose.yml            # Orquestación Docker
├── requirements.txt              # Dependencias Python
├── .dockerignore                 # Archivos ignorados por Docker
├── .gitignore                    # Archivos ignorados por Git
│
├── README.md                     # Documentación principal
├── INICIO_RAPIDO.md             # Guía de inicio rápido
├── DEPLOY_RENDER.md             # Guía de despliegue
├── ARQUITECTURA.md              # Este archivo
│
├── postman_collection.json       # Colección Postman
├── run.ps1                       # Script para ejecutar
└── test_local.ps1               # Script de pruebas
```

## Patrones de Diseño Utilizados

1. **Repository Pattern**: Abstracción de persistencia
2. **Dependency Inversion**: Interfaces en dominio, implementación en infraestructura
3. **Use Case Pattern**: Cada acción de usuario = un caso de uso
4. **DTO Pattern**: Transferencia de datos entre capas
5. **Aggregate Pattern**: Envio como raíz del agregado
6. **Value Object Pattern**: Objetos inmutables sin identidad
7. **Factory Pattern**: `create_app()` en Flask
8. **Adapter Pattern**: Adaptadores para contextos externos

## Próximos Pasos de Evolución

### 🔄 Persistencia
```python
# Cambiar de in-memory a PostgreSQL
class PostgresEnvioRepository(IEnvioRepository):
    def guardar(self, envio: Envio) -> Envio:
        # Implementación con SQLAlchemy
        ...
```

### 📨 Event-Driven
```python
# Agregar eventos de dominio
class EnvioCreado(DomainEvent):
    envio_id: str
    codigo_seguimiento: str
    
# Publisher para RabbitMQ/Kafka
event_bus.publish(EnvioCreado(...))
```

### 🔐 Autenticación
```python
# Agregar JWT authentication
@envios_bp.route('/', methods=['POST'])
@require_auth
def crear_envio():
    ...
```

### 📊 Observabilidad
```python
# Agregar métricas y tracing
from opentelemetry import trace

@trace
def crear_envio_usecase():
    ...
```
