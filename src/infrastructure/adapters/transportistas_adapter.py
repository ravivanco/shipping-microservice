"""
Adaptador REST para comunicación con contexto de Transportistas
"""
import requests
import logging
from typing import Optional, Dict, Any

from .interfaces import ITransportistasAdapter, SolicitudTransportista


logger = logging.getLogger(__name__)


class TransportistasRestAdapter(ITransportistasAdapter):
    """Implementación REST para comunicación con Transportistas"""
    
    def __init__(self, base_url: str, timeout: int = 5):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
    
    def solicitar_transportista(self, solicitud: SolicitudTransportista) -> Optional[Dict[str, Any]]:
        """Solicita asignación de transportista via REST API"""
        try:
            url = f"{self.base_url}/api/transportistas/solicitar"
            payload = {
                "envio_id": solicitud.envio_id,
                "origen": solicitud.origen,
                "destino": solicitud.destino,
                "tipo_envio": solicitud.tipo_envio,
                "peso_kg": solicitud.peso_kg,
                "fecha_requerida": solicitud.fecha_requerida
            }
            
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            logger.info(f"Transportista solicitado para envío: {solicitud.envio_id}")
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error solicitando transportista: {str(e)}")
            return None
    
    def notificar_envio_listo(self, transportista_id: str, envio_id: str) -> bool:
        """Notifica al transportista que el envío está listo"""
        try:
            url = f"{self.base_url}/api/transportistas/{transportista_id}/notificar"
            payload = {
                "envio_id": envio_id,
                "mensaje": "Envío listo para recoger"
            }
            
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            logger.info(f"Transportista notificado: {transportista_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error notificando transportista: {str(e)}")
            return False
    
    def obtener_disponibilidad(self, transportista_id: str) -> bool:
        """Consulta disponibilidad de un transportista"""
        try:
            url = f"{self.base_url}/api/transportistas/{transportista_id}/disponibilidad"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            return data.get("disponible", False)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error consultando disponibilidad: {str(e)}")
            return False


class TransportistasMockAdapter(ITransportistasAdapter):
    """Implementación mock para desarrollo sin dependencias externas"""
    
    def solicitar_transportista(self, solicitud: SolicitudTransportista) -> Optional[Dict[str, Any]]:
        logger.info(f"[MOCK] Solicitud transportista: {solicitud}")
        return {
            "transportista_id": "trans-001",
            "nombre": "Juan Pérez",
            "telefono": "+34666777888",
            "vehiculo": "Furgoneta",
            "tiempo_estimado_llegada": "30 minutos"
        }
    
    def notificar_envio_listo(self, transportista_id: str, envio_id: str) -> bool:
        logger.info(f"[MOCK] Notificar envío listo - Transportista: {transportista_id}, Envío: {envio_id}")
        return True
    
    def obtener_disponibilidad(self, transportista_id: str) -> bool:
        logger.info(f"[MOCK] Consultando disponibilidad: {transportista_id}")
        return True
