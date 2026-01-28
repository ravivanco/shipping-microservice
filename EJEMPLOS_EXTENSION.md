# 🎓 Ejemplos de Extensión

Esta guía muestra cómo extender el microservicio con nuevas funcionalidades.

## 📝 Índice

1. [Cambiar a Base de Datos PostgreSQL](#1-cambiar-a-base-de-datos-postgresql)
2. [Agregar Autenticación JWT](#2-agregar-autenticación-jwt)
3. [Implementar Colas de Mensajes](#3-implementar-colas-de-mensajes)
4. [Agregar Eventos de Dominio](#4-agregar-eventos-de-dominio)
5. [Nuevo Caso de Uso: Reagendar Entrega](#5-nuevo-caso-de-uso-reagendar-entrega)

---

## 1. Cambiar a Base de Datos PostgreSQL

### Paso 1: Agregar dependencias

```python
# requirements.txt
Flask==3.0.0
flask-cors==4.0.0
requests==2.31.0
gunicorn==21.2.0
sqlalchemy==2.0.23        # ← NUEVO
psycopg2-binary==2.9.9    # ← NUEVO
alembic==1.13.1          # ← NUEVO (migraciones)
```

### Paso 2: Crear modelo SQLAlchemy

```python
# src/infrastructure/persistence/models.py
from sqlalchemy import Column, String, Float, Boolean, DateTime, Enum, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class EnvioModel(Base):
    __tablename__ = 'envios'
    
    envio_id = Column(String, primary_key=True)
    codigo_seguimiento = Column(String, unique=True, nullable=False)
    pedido_id = Column(String, nullable=False)
    
    # Direcciones (JSON)
    origen = Column(JSON, nullable=False)
    destino = Column(JSON, nullable=False)
    
    # Destinatario (JSON)
    destinatario = Column(JSON, nullable=False)
    
    # Dimensiones
    peso_kg = Column(Float, nullable=False)
    alto_cm = Column(Float, nullable=False)
    ancho_cm = Column(Float, nullable=False)
    largo_cm = Column(Float, nullable=False)
    
    # Estado
    estado = Column(String, nullable=False)
    tipo_envio = Column(String, nullable=False)
    
    # Fechas
    fecha_creacion = Column(DateTime, default=datetime.now)
    fecha_estimada_entrega = Column(DateTime)
    fecha_entrega_real = Column(DateTime)
    
    # Transportista (JSON)
    transportista = Column(JSON)
    
    # Historial (JSON array)
    historial_eventos = Column(JSON, default=list)
    
    # Otros
    observaciones = Column(String)
    requiere_firma = Column(Boolean, default=False)
```

### Paso 3: Implementar repositorio PostgreSQL

```python
# src/infrastructure/persistence/postgres_repository.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Optional, List
import json

from ...domain.repositories import IEnvioRepository
from ...domain.aggregates import Envio
from ...domain.value_objects import EstadoEnvio
from .models import EnvioModel, Base

class PostgresEnvioRepository(IEnvioRepository):
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def guardar(self, envio: Envio) -> Envio:
        # Convertir agregado a modelo
        model = self._to_model(envio)
        
        # Merge (insert o update)
        self.session.merge(model)
        self.session.commit()
        
        return envio
    
    def obtener_por_id(self, envio_id: str) -> Optional[Envio]:
        model = self.session.query(EnvioModel).filter_by(envio_id=envio_id).first()
        if not model:
            return None
        return self._to_aggregate(model)
    
    def obtener_por_codigo_seguimiento(self, codigo: str) -> Optional[Envio]:
        model = self.session.query(EnvioModel).filter_by(codigo_seguimiento=codigo).first()
        if not model:
            return None
        return self._to_aggregate(model)
    
    def _to_model(self, envio: Envio) -> EnvioModel:
        """Convierte agregado a modelo de DB"""
        return EnvioModel(
            envio_id=envio.envio_id,
            codigo_seguimiento=str(envio.codigo_seguimiento),
            pedido_id=envio.informacion_pedido.pedido_id,
            origen={
                "calle": envio.direccion_origen.calle,
                "numero": envio.direccion_origen.numero,
                "ciudad": envio.direccion_origen.ciudad,
                "codigo_postal": envio.direccion_origen.codigo_postal,
                "provincia": envio.direccion_origen.provincia,
                "pais": envio.direccion_origen.pais
            },
            destino={
                "calle": envio.direccion_destino.calle,
                "numero": envio.direccion_destino.numero,
                "ciudad": envio.direccion_destino.ciudad,
                "codigo_postal": envio.direccion_destino.codigo_postal,
                "provincia": envio.direccion_destino.provincia,
                "pais": envio.direccion_destino.pais,
                "referencia": envio.direccion_destino.referencia
            },
            destinatario={
                "nombre": envio.destinatario.nombre_completo,
                "telefono": envio.destinatario.telefono,
                "email": envio.destinatario.email
            },
            peso_kg=envio.dimensiones.peso_kg,
            alto_cm=envio.dimensiones.alto_cm,
            ancho_cm=envio.dimensiones.ancho_cm,
            largo_cm=envio.dimensiones.largo_cm,
            estado=envio.estado.value,
            tipo_envio=envio.tipo_envio.value,
            fecha_creacion=envio.fecha_creacion,
            fecha_estimada_entrega=envio.fecha_estimada_entrega,
            fecha_entrega_real=envio.fecha_entrega_real,
            transportista={
                "transportista_id": envio.transportista_asignado.transportista_id,
                "nombre": envio.transportista_asignado.nombre
            } if envio.transportista_asignado else None,
            historial_eventos=[
                {
                    "id": evento.id,
                    "estado": evento.estado.value,
                    "fecha_hora": evento.fecha_hora.isoformat(),
                    "ubicacion": evento.ubicacion,
                    "descripcion": evento.descripcion,
                    "responsable": evento.responsable
                }
                for evento in envio.historial_eventos
            ],
            observaciones=envio.observaciones,
            requiere_firma=envio.requiere_firma
        )
    
    def _to_aggregate(self, model: EnvioModel) -> Envio:
        """Convierte modelo de DB a agregado"""
        # Reconstruir el agregado desde el modelo
        # (implementación similar a _to_model pero inversa)
        ...
```

### Paso 4: Cambiar en app.py

```python
# src/presentation/app.py
import os

def create_app():
    app = Flask(__name__)
    
    # Configurar repositorio según variable de entorno
    database_url = os.getenv('DATABASE_URL')
    
    if database_url:
        # Producción: PostgreSQL
        from ..infrastructure.persistence.postgres_repository import PostgresEnvioRepository
        envio_repository = PostgresEnvioRepository(database_url)
    else:
        # Desarrollo: In-Memory
        from ..infrastructure.persistence.in_memory_repository import InMemoryEnvioRepository
        envio_repository = InMemoryEnvioRepository()
    
    # ... resto del código
```

### Paso 5: Configurar en Render

En Render, agregar variable de entorno:
```
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

---

## 2. Agregar Autenticación JWT

### Paso 1: Agregar dependencia

```python
# requirements.txt
PyJWT==2.8.0  # ← NUEVO
```

### Paso 2: Crear middleware de autenticación

```python
# src/presentation/middleware/auth.py
from functools import wraps
from flask import request, jsonify
import jwt
import os

SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key')

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({"error": "Token no proporcionado"}), 401
        
        try:
            # Remover "Bearer " del token
            if token.startswith('Bearer '):
                token = token[7:]
            
            # Verificar token
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            request.user_id = payload.get('user_id')
            
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expirado"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token inválido"}), 401
        
        return f(*args, **kwargs)
    
    return decorated
```

### Paso 3: Aplicar a los endpoints

```python
# src/presentation/controllers/envios_controller.py
from ..middleware.auth import require_auth

@envios_bp.route('/', methods=['POST'])
@require_auth  # ← NUEVO
def crear_envio():
    user_id = request.user_id  # ID del usuario autenticado
    # ... resto del código
```

---

## 3. Implementar Colas de Mensajes (RabbitMQ)

### Paso 1: Agregar dependencia

```python
# requirements.txt
pika==1.3.2  # Cliente RabbitMQ
```

### Paso 2: Crear adaptador de mensajería

```python
# src/infrastructure/messaging/rabbitmq_adapter.py
import pika
import json
import logging

logger = logging.getLogger(__name__)

class RabbitMQAdapter:
    def __init__(self, host: str = 'localhost', queue_name: str = 'envios'):
        self.host = host
        self.queue_name = queue_name
        self.connection = None
        self.channel = None
    
    def connect(self):
        """Conectar a RabbitMQ"""
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=self.host)
        )
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=self.queue_name, durable=True)
    
    def publish(self, message: dict):
        """Publicar mensaje"""
        if not self.channel:
            self.connect()
        
        self.channel.basic_publish(
            exchange='',
            routing_key=self.queue_name,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Mensaje persistente
            )
        )
        logger.info(f"Mensaje publicado: {message}")
    
    def close(self):
        """Cerrar conexión"""
        if self.connection:
            self.connection.close()

# src/infrastructure/messaging/event_publisher.py
class EventPublisher:
    def __init__(self, rabbitmq_adapter: RabbitMQAdapter):
        self.rabbitmq = rabbitmq_adapter
    
    def envio_creado(self, envio_id: str, codigo_seguimiento: str, pedido_id: str):
        """Publicar evento: Envío creado"""
        event = {
            "event_type": "EnvioCreado",
            "data": {
                "envio_id": envio_id,
                "codigo_seguimiento": codigo_seguimiento,
                "pedido_id": pedido_id
            },
            "timestamp": datetime.now().isoformat()
        }
        self.rabbitmq.publish(event)
    
    def estado_actualizado(self, envio_id: str, nuevo_estado: str):
        """Publicar evento: Estado actualizado"""
        event = {
            "event_type": "EstadoActualizado",
            "data": {
                "envio_id": envio_id,
                "nuevo_estado": nuevo_estado
            },
            "timestamp": datetime.now().isoformat()
        }
        self.rabbitmq.publish(event)
```

### Paso 3: Usar en los casos de uso

```python
# src/application/crear_envio_usecase.py
class CrearEnvioUseCase:
    def __init__(
        self,
        envio_repository: IEnvioRepository,
        event_publisher: EventPublisher  # ← NUEVO
    ):
        self.envio_repository = envio_repository
        self.event_publisher = event_publisher
    
    def execute(self, dto: CrearEnvioDTO) -> EnvioResponseDTO:
        # ... crear envío
        envio_guardado = self.envio_repository.guardar(envio)
        
        # Publicar evento
        self.event_publisher.envio_creado(
            envio_guardado.envio_id,
            str(envio_guardado.codigo_seguimiento),
            envio_guardado.informacion_pedido.pedido_id
        )
        
        return self._mapear_a_response_dto(envio_guardado)
```

---

## 4. Agregar Eventos de Dominio

### Paso 1: Crear eventos de dominio

```python
# src/domain/events.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class DomainEvent:
    """Evento base del dominio"""
    occurred_at: datetime = datetime.now()

@dataclass
class EnvioCreado(DomainEvent):
    """Evento: Envío creado"""
    envio_id: str
    codigo_seguimiento: str
    pedido_id: str

@dataclass
class EstadoCambiado(DomainEvent):
    """Evento: Estado del envío cambió"""
    envio_id: str
    estado_anterior: str
    estado_nuevo: str
    ubicacion: Optional[str] = None

@dataclass
class TransportistaAsignado(DomainEvent):
    """Evento: Transportista asignado"""
    envio_id: str
    transportista_id: str
    transportista_nombre: str
```

### Paso 2: Modificar el agregado para generar eventos

```python
# src/domain/aggregates.py
from typing import List
from .events import DomainEvent, EnvioCreado, EstadoCambiado

@dataclass
class Envio:
    # ... campos existentes
    
    _domain_events: List[DomainEvent] = field(default_factory=list, init=False)
    
    def __post_init__(self):
        # ... código existente
        
        # Registrar evento de creación
        self._domain_events.append(
            EnvioCreado(
                envio_id=self.envio_id,
                codigo_seguimiento=str(self.codigo_seguimiento),
                pedido_id=self.informacion_pedido.pedido_id
            )
        )
    
    def iniciar_transito(self):
        estado_anterior = self.estado
        self.estado = EstadoEnvio.EN_TRANSITO
        
        # Registrar evento
        self._domain_events.append(
            EstadoCambiado(
                envio_id=self.envio_id,
                estado_anterior=estado_anterior.value,
                estado_nuevo=self.estado.value
            )
        )
        
        self._registrar_evento(...)
    
    def get_domain_events(self) -> List[DomainEvent]:
        """Obtener eventos de dominio"""
        return self._domain_events.copy()
    
    def clear_domain_events(self):
        """Limpiar eventos después de procesarlos"""
        self._domain_events.clear()
```

### Paso 3: Procesar eventos en el caso de uso

```python
# src/application/crear_envio_usecase.py
class CrearEnvioUseCase:
    def execute(self, dto: CrearEnvioDTO) -> EnvioResponseDTO:
        # Crear y guardar envío
        envio = Envio(...)
        envio_guardado = self.envio_repository.guardar(envio)
        
        # Procesar eventos de dominio
        for event in envio_guardado.get_domain_events():
            if isinstance(event, EnvioCreado):
                self.event_publisher.publish(event)
        
        envio_guardado.clear_domain_events()
        
        return self._mapear_a_response_dto(envio_guardado)
```

---

## 5. Nuevo Caso de Uso: Reagendar Entrega

### Paso 1: Crear DTO

```python
# src/application/dtos.py
@dataclass
class ReagendarEntregaDTO:
    """DTO para reagendar fecha de entrega"""
    envio_id: str
    nueva_fecha: datetime
    motivo: str
```

### Paso 2: Agregar lógica al agregado

```python
# src/domain/aggregates.py
class Envio:
    def reagendar_entrega(self, nueva_fecha: datetime, motivo: str):
        """Reagenda la fecha de entrega"""
        if self.estado in [EstadoEnvio.ENTREGADO, EstadoEnvio.CANCELADO]:
            raise EstadoInvalido("No se puede reagendar un envío finalizado")
        
        if nueva_fecha < datetime.now():
            raise DatosInvalidos("La nueva fecha debe ser futura")
        
        fecha_anterior = self.fecha_estimada_entrega
        self.fecha_estimada_entrega = nueva_fecha
        
        self._registrar_evento(
            self.estado,
            f"Entrega reagendada: {motivo}. Nueva fecha: {nueva_fecha.strftime('%d/%m/%Y')}",
            self.obtener_ubicacion_actual()
        )
```

### Paso 3: Crear caso de uso

```python
# src/application/reagendar_entrega_usecase.py
from ..domain.repositories import IEnvioRepository
from ..domain.exceptions import EnvioNoEncontrado
from .dtos import ReagendarEntregaDTO, EnvioResponseDTO

class ReagendarEntregaUseCase:
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute(self, dto: ReagendarEntregaDTO) -> EnvioResponseDTO:
        # Obtener envío
        envio = self.envio_repository.obtener_por_id(dto.envio_id)
        if not envio:
            raise EnvioNoEncontrado(dto.envio_id)
        
        # Reagendar
        envio.reagendar_entrega(dto.nueva_fecha, dto.motivo)
        
        # Guardar
        envio_actualizado = self.envio_repository.guardar(envio)
        
        # Retornar DTO
        from .crear_envio_usecase import CrearEnvioUseCase
        return CrearEnvioUseCase(self.envio_repository)._mapear_a_response_dto(envio_actualizado)
```

### Paso 4: Agregar endpoint

```python
# src/presentation/controllers/envios_controller.py
def create_envios_routes(
    crear_envio_usecase,
    # ... otros use cases
    reagendar_entrega_usecase  # ← NUEVO
):
    @envios_bp.route('/<envio_id>/reagendar', methods=['PUT'])
    def reagendar_entrega(envio_id: str):
        """PUT /api/envios/{envio_id}/reagendar - Reagendar entrega"""
        try:
            data = request.get_json()
            
            dto = ReagendarEntregaDTO(
                envio_id=envio_id,
                nueva_fecha=datetime.fromisoformat(data['nueva_fecha']),
                motivo=data['motivo']
            )
            
            result = reagendar_entrega_usecase.execute(dto)
            
            return jsonify({
                "success": True,
                "data": {...},
                "message": "Entrega reagendada exitosamente"
            }), 200
            
        except EnvioNoEncontrado as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
```

---

## 🎯 Resumen

Estos ejemplos muestran cómo la Arquitectura Limpia facilita la extensión:

1. **Cambio de persistencia**: Solo modificás la capa de infraestructura
2. **Agregar autenticación**: Middleware en presentación, sin tocar dominio
3. **Colas de mensajes**: Adaptadores en infraestructura
4. **Eventos de dominio**: Lógica en dominio, procesamiento en aplicación
5. **Nuevos casos de uso**: Seguís el mismo patrón establecido

**Principio clave**: El dominio permanece puro y aislado de detalles técnicos.
