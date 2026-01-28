"""
Adaptador REST para comunicación con contexto de Pedidos
"""
import requests
import logging
from typing import Optional, Dict, Any

from .interfaces import IPedidosAdapter, NotificacionPedido


logger = logging.getLogger(__name__)


class PedidosRestAdapter(IPedidosAdapter):
    """Implementación REST para comunicación con Pedidos"""
    
    def __init__(self, base_url: str, timeout: int = 5):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
    
    def notificar_envio_creado(self, notificacion: NotificacionPedido) -> bool:
        """Notifica creación de envío via REST API"""
        try:
            url = f"{self.base_url}/api/pedidos/{notificacion.pedido_id}/envio"
            payload = {
                "envio_id": notificacion.envio_id,
                "codigo_seguimiento": notificacion.codigo_seguimiento,
                "estado": notificacion.estado_envio,
                "mensaje": notificacion.mensaje
            }
            
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            logger.info(f"Notificación enviada a Pedidos: {notificacion.pedido_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error notificando a Pedidos: {str(e)}")
            return False
    
    def notificar_cambio_estado(self, notificacion: NotificacionPedido) -> bool:
        """Notifica cambio de estado via REST API"""
        try:
            url = f"{self.base_url}/api/pedidos/{notificacion.pedido_id}/envio/estado"
            payload = {
                "envio_id": notificacion.envio_id,
                "codigo_seguimiento": notificacion.codigo_seguimiento,
                "nuevo_estado": notificacion.estado_envio,
                "mensaje": notificacion.mensaje
            }
            
            response = requests.put(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            logger.info(f"Cambio de estado notificado a Pedidos: {notificacion.pedido_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error notificando cambio de estado: {str(e)}")
            return False
    
    def obtener_info_pedido(self, pedido_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene información de un pedido"""
        try:
            url = f"{self.base_url}/api/pedidos/{pedido_id}"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo info de pedido: {str(e)}")
            return None


class PedidosMockAdapter(IPedidosAdapter):
    """Implementación mock para desarrollo sin dependencias externas"""
    
    def notificar_envio_creado(self, notificacion: NotificacionPedido) -> bool:
        logger.info(f"[MOCK] Notificación envío creado: {notificacion}")
        return True
    
    def notificar_cambio_estado(self, notificacion: NotificacionPedido) -> bool:
        logger.info(f"[MOCK] Notificación cambio estado: {notificacion}")
        return True
    
    def obtener_info_pedido(self, pedido_id: str) -> Optional[Dict[str, Any]]:
        logger.info(f"[MOCK] Obteniendo info pedido: {pedido_id}")
        return {
            "pedido_id": pedido_id,
            "cliente_id": "cliente-123",
            "total": 150.00,
            "estado": "confirmado"
        }
