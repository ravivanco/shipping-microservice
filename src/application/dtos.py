"""
DTOs - Data Transfer Objects
Objetos para transferir datos entre capas
"""
from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime


@dataclass
class CrearEnvioDTO:
    """DTO para crear un nuevo envío"""
    pedido_id: str
    # Dirección origen
    origen_calle: str
    origen_numero: str
    origen_ciudad: str
    origen_codigo_postal: str
    origen_provincia: str
    origen_pais: str
    # Dirección destino
    destino_calle: str
    destino_numero: str
    destino_ciudad: str
    destino_codigo_postal: str
    destino_provincia: str
    destino_pais: str
    # Destinatario
    destinatario_nombre: str
    destinatario_telefono: str
    # Campos opcionales / con valores por defecto (deben ir al final)
    destino_referencia: Optional[str] = None
    destinatario_email: Optional[str] = None
    # Dimensiones
    peso_kg: float = 1.0
    alto_cm: float = 10.0
    ancho_cm: float = 10.0
    largo_cm: float = 10.0
    # Tipo de envío
    tipo_envio: str = "estandar"
    observaciones: Optional[str] = None
    requiere_firma: bool = False
    numero_orden: Optional[str] = None


@dataclass
class ActualizarEstadoDTO:
    """DTO para actualizar el estado de un envío"""
    envio_id: str
    nuevo_estado: str
    ubicacion: Optional[str] = None
    descripcion: Optional[str] = None
    nombre_receptor: Optional[str] = None
    motivo: Optional[str] = None


@dataclass
class AsignarTransportistaDTO:
    """DTO para asignar transportista"""
    envio_id: str
    transportista_id: str
    transportista_nombre: str
    transportista_telefono: Optional[str] = None
    transportista_vehiculo: Optional[str] = None


@dataclass
class EnvioResponseDTO:
    """DTO de respuesta con información del envío"""
    envio_id: str
    codigo_seguimiento: str
    pedido_id: str
    estado: str
    tipo_envio: str
    direccion_destino: str
    destinatario: str
    fecha_creacion: str
    fecha_estimada_entrega: Optional[str]
    fecha_entrega_real: Optional[str]
    transportista: Optional[dict]
    costo_estimado: float
    ubicacion_actual: Optional[str]
    esta_retrasado: bool
    observaciones: Optional[str]


@dataclass
class EventoSeguimientoDTO:
    """DTO para eventos de seguimiento"""
    estado: str
    fecha_hora: str
    ubicacion: Optional[str]
    descripcion: Optional[str]
    responsable: Optional[str]


@dataclass
class SeguimientoResponseDTO:
    """DTO de respuesta para consulta de seguimiento"""
    envio_id: str
    codigo_seguimiento: str
    estado_actual: str
    ubicacion_actual: Optional[str]
    destinatario: str
    direccion_destino: str
    fecha_estimada_entrega: Optional[str]
    historial: List[EventoSeguimientoDTO]
