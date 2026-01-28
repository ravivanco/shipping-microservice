"""
Interfaces de Adaptadores para comunicación con contextos externos
Comunicación flexible: REST API o Message Queue
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class NotificacionPedido:
    """Notificación hacia el contexto de Pedidos"""
    pedido_id: str
    envio_id: str
    codigo_seguimiento: str
    estado_envio: str
    mensaje: str


@dataclass
class SolicitudTransportista:
    """Solicitud hacia el contexto de Transportistas"""
    envio_id: str
    origen: str
    destino: str
    tipo_envio: str
    peso_kg: float
    fecha_requerida: str


class IPedidosAdapter(ABC):
    """Interfaz para comunicación con el contexto de Pedidos"""
    
    @abstractmethod
    def notificar_envio_creado(self, notificacion: NotificacionPedido) -> bool:
        """Notifica que se ha creado un envío para un pedido"""
        pass
    
    @abstractmethod
    def notificar_cambio_estado(self, notificacion: NotificacionPedido) -> bool:
        """Notifica cambio de estado del envío"""
        pass
    
    @abstractmethod
    def obtener_info_pedido(self, pedido_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene información de un pedido"""
        pass


class ITransportistasAdapter(ABC):
    """Interfaz para comunicación con el contexto de Transportistas"""
    
    @abstractmethod
    def solicitar_transportista(self, solicitud: SolicitudTransportista) -> Optional[Dict[str, Any]]:
        """Solicita asignación de transportista"""
        pass
    
    @abstractmethod
    def notificar_envio_listo(self, transportista_id: str, envio_id: str) -> bool:
        """Notifica al transportista que el envío está listo"""
        pass
    
    @abstractmethod
    def obtener_disponibilidad(self, transportista_id: str) -> bool:
        """Consulta disponibilidad de un transportista"""
        pass
