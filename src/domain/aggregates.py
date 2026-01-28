"""
Agregado Envio - Raíz del agregado según DDD
Controla el ciclo de vida y garantiza la consistencia del dominio
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid

from .value_objects import (
    EstadoEnvio, TipoEnvio, Direccion, Dimensiones,
    DatosDestinatario, CodigoSeguimiento, InformacionPedido
)
from .entities import EventoSeguimiento, Transportista


@dataclass
class Envio:
    """
    Agregado Raíz: Envio
    Encapsula toda la lógica de negocio relacionada con los envíos
    """
    # Identidad
    envio_id: str
    codigo_seguimiento: CodigoSeguimiento
    
    # Información del pedido
    informacion_pedido: InformacionPedido
    
    # Datos de envío
    direccion_origen: Direccion
    direccion_destino: Direccion
    destinatario: DatosDestinatario
    dimensiones: Dimensiones
    tipo_envio: TipoEnvio
    
    # Estado y fechas
    estado: EstadoEnvio = EstadoEnvio.PENDIENTE
    fecha_creacion: datetime = field(default_factory=datetime.now)
    fecha_estimada_entrega: Optional[datetime] = None
    fecha_entrega_real: Optional[datetime] = None
    
    # Seguimiento y transportista
    historial_eventos: List[EventoSeguimiento] = field(default_factory=list)
    transportista_asignado: Optional[Transportista] = None
    
    # Observaciones
    observaciones: Optional[str] = None
    requiere_firma: bool = False
    
    def __post_init__(self):
        """Validaciones del agregado"""
        if not self.envio_id:
            raise ValueError("El ID del envío es obligatorio")
        
        # Crear evento inicial
        if not self.historial_eventos:
            self._agregar_evento_inicial()
    
    def _agregar_evento_inicial(self):
        """Agrega el evento inicial de creación"""
        evento = EventoSeguimiento(
            id=str(uuid.uuid4()),
            estado=EstadoEnvio.PENDIENTE,
            fecha_hora=self.fecha_creacion,
            descripcion="Envío creado y en espera de procesamiento",
            ubicacion=self.direccion_origen.ciudad
        )
        self.historial_eventos.append(evento)
    
    # === MÉTODOS DE NEGOCIO DEL AGREGADO ===
    
    def iniciar_preparacion(self):
        """Inicia la preparación del envío"""
        if self.estado != EstadoEnvio.PENDIENTE:
            raise ValueError(f"No se puede iniciar preparación desde estado {self.estado.value}")
        
        self.estado = EstadoEnvio.EN_PREPARACION
        self._registrar_evento(
            EstadoEnvio.EN_PREPARACION,
            "Envío en preparación en almacén",
            self.direccion_origen.ciudad
        )
    
    def asignar_transportista(self, transportista: Transportista):
        """Asigna un transportista al envío"""
        if self.estado not in [EstadoEnvio.PENDIENTE, EstadoEnvio.EN_PREPARACION]:
            raise ValueError(f"No se puede asignar transportista en estado {self.estado.value}")
        
        self.transportista_asignado = transportista
        self._registrar_evento(
            self.estado,
            f"Transportista asignado: {transportista.nombre}",
            self.direccion_origen.ciudad,
            transportista.nombre
        )
    
    def iniciar_transito(self):
        """Marca el envío como en tránsito"""
        if self.estado != EstadoEnvio.EN_PREPARACION:
            raise ValueError(f"No se puede iniciar tránsito desde estado {self.estado.value}")
        
        if not self.transportista_asignado:
            raise ValueError("No se puede iniciar tránsito sin transportista asignado")
        
        self.estado = EstadoEnvio.EN_TRANSITO
        self._registrar_evento(
            EstadoEnvio.EN_TRANSITO,
            "Envío recogido y en tránsito",
            self.direccion_origen.ciudad,
            self.transportista_asignado.nombre if self.transportista_asignado else None
        )
    
    def marcar_en_reparto(self, ubicacion: str):
        """Marca el envío como en reparto"""
        if self.estado != EstadoEnvio.EN_TRANSITO:
            raise ValueError(f"No se puede marcar en reparto desde estado {self.estado.value}")
        
        self.estado = EstadoEnvio.EN_REPARTO
        self._registrar_evento(
            EstadoEnvio.EN_REPARTO,
            "Envío en reparto - Entrega inminente",
            ubicacion,
            self.transportista_asignado.nombre if self.transportista_asignado else None
        )
    
    def marcar_entregado(self, nombre_receptor: Optional[str] = None):
        """Marca el envío como entregado"""
        if self.estado not in [EstadoEnvio.EN_REPARTO, EstadoEnvio.EN_TRANSITO]:
            raise ValueError(f"No se puede marcar como entregado desde estado {self.estado.value}")
        
        self.estado = EstadoEnvio.ENTREGADO
        self.fecha_entrega_real = datetime.now()
        
        descripcion = "Envío entregado exitosamente"
        if nombre_receptor:
            descripcion += f" - Recibido por: {nombre_receptor}"
        
        self._registrar_evento(
            EstadoEnvio.ENTREGADO,
            descripcion,
            self.direccion_destino.ciudad,
            self.transportista_asignado.nombre if self.transportista_asignado else None
        )
    
    def marcar_devuelto(self, motivo: str):
        """Marca el envío como devuelto"""
        if self.estado in [EstadoEnvio.ENTREGADO, EstadoEnvio.CANCELADO]:
            raise ValueError(f"No se puede devolver desde estado {self.estado.value}")
        
        self.estado = EstadoEnvio.DEVUELTO
        self._registrar_evento(
            EstadoEnvio.DEVUELTO,
            f"Envío devuelto - Motivo: {motivo}",
            self.direccion_destino.ciudad,
            self.transportista_asignado.nombre if self.transportista_asignado else None
        )
    
    def cancelar_envio(self, motivo: str):
        """Cancela el envío"""
        if self.estado in [EstadoEnvio.ENTREGADO, EstadoEnvio.EN_TRANSITO, EstadoEnvio.EN_REPARTO]:
            raise ValueError(f"No se puede cancelar desde estado {self.estado.value}")
        
        self.estado = EstadoEnvio.CANCELADO
        self._registrar_evento(
            EstadoEnvio.CANCELADO,
            f"Envío cancelado - Motivo: {motivo}",
            self.direccion_origen.ciudad
        )
    
    def actualizar_ubicacion(self, ubicacion: str, descripcion: Optional[str] = None):
        """Actualiza la ubicación actual del envío"""
        if self.estado in [EstadoEnvio.ENTREGADO, EstadoEnvio.CANCELADO, EstadoEnvio.DEVUELTO]:
            raise ValueError("No se puede actualizar ubicación en estado final")
        
        desc = descripcion or f"Envío en {ubicacion}"
        self._registrar_evento(self.estado, desc, ubicacion)
    
    def _registrar_evento(
        self,
        estado: EstadoEnvio,
        descripcion: str,
        ubicacion: Optional[str] = None,
        responsable: Optional[str] = None
    ):
        """Registra un nuevo evento en el historial"""
        evento = EventoSeguimiento(
            id=str(uuid.uuid4()),
            estado=estado,
            fecha_hora=datetime.now(),
            ubicacion=ubicacion,
            descripcion=descripcion,
            responsable=responsable
        )
        self.historial_eventos.append(evento)
    
    # === MÉTODOS DE CONSULTA ===
    
    def esta_en_transito(self) -> bool:
        """Verifica si el envío está en tránsito"""
        return self.estado in [EstadoEnvio.EN_TRANSITO, EstadoEnvio.EN_REPARTO]
    
    def esta_finalizado(self) -> bool:
        """Verifica si el envío llegó a un estado final"""
        return self.estado in [EstadoEnvio.ENTREGADO, EstadoEnvio.CANCELADO, EstadoEnvio.DEVUELTO]
    
    def obtener_ubicacion_actual(self) -> Optional[str]:
        """Obtiene la ubicación actual del envío"""
        if self.historial_eventos:
            return self.historial_eventos[-1].ubicacion
        return None
    
    def calcular_costo_estimado(self) -> float:
        """Calcula el costo estimado del envío basado en peso y tipo"""
        costo_base = 5.0
        
        # Costo por peso
        costo_peso = self.dimensiones.peso_kg * 0.5
        
        # Multiplicador por tipo de envío
        multiplicadores = {
            TipoEnvio.ESTANDAR: 1.0,
            TipoEnvio.EXPRESS: 1.5,
            TipoEnvio.PRIORITARIO: 2.0
        }
        
        costo_total = (costo_base + costo_peso) * multiplicadores[self.tipo_envio]
        
        # Recargo por paquete grande
        if self.dimensiones.es_paquete_grande():
            costo_total *= 1.3
        
        return round(costo_total, 2)
    
    def dias_desde_creacion(self) -> int:
        """Calcula los días transcurridos desde la creación"""
        delta = datetime.now() - self.fecha_creacion
        return delta.days
    
    def esta_retrasado(self) -> bool:
        """Verifica si el envío está retrasado"""
        if not self.fecha_estimada_entrega or self.esta_finalizado():
            return False
        return datetime.now() > self.fecha_estimada_entrega
    
    def __eq__(self, other):
        if not isinstance(other, Envio):
            return False
        return self.envio_id == other.envio_id
    
    def __hash__(self):
        return hash(self.envio_id)
