"""
Repositorio en Memoria - Implementación para desarrollo/testing
"""
from typing import Dict, List, Optional
from copy import deepcopy

from ...domain.repositories import IEnvioRepository
from ...domain.aggregates import Envio
from ...domain.value_objects import EstadoEnvio


class InMemoryEnvioRepository(IEnvioRepository):
    """Implementación en memoria del repositorio de envíos"""
    
    def __init__(self):
        self._envios: Dict[str, Envio] = {}
    
    def guardar(self, envio: Envio) -> Envio:
        """Guarda o actualiza un envío"""
        # Hacer una copia profunda para evitar mutaciones externas
        envio_copia = deepcopy(envio)
        self._envios[envio.envio_id] = envio_copia
        return deepcopy(envio_copia)
    
    def obtener_por_id(self, envio_id: str) -> Optional[Envio]:
        """Obtiene un envío por su ID"""
        envio = self._envios.get(envio_id)
        return deepcopy(envio) if envio else None
    
    def obtener_por_codigo_seguimiento(self, codigo: str) -> Optional[Envio]:
        """Obtiene un envío por código de seguimiento"""
        for envio in self._envios.values():
            if str(envio.codigo_seguimiento) == codigo:
                return deepcopy(envio)
        return None
    
    def obtener_por_pedido(self, pedido_id: str) -> List[Envio]:
        """Obtiene todos los envíos de un pedido"""
        envios = [
            deepcopy(envio) 
            for envio in self._envios.values()
            if envio.informacion_pedido.pedido_id == pedido_id
        ]
        return envios
    
    def obtener_todos(self) -> List[Envio]:
        """Obtiene todos los envíos"""
        return [deepcopy(envio) for envio in self._envios.values()]
    
    def obtener_por_estado(self, estado: EstadoEnvio) -> List[Envio]:
        """Obtiene envíos filtrados por estado"""
        envios = [
            deepcopy(envio)
            for envio in self._envios.values()
            if envio.estado == estado
        ]
        return envios
    
    def obtener_por_transportista(self, transportista_id: str) -> List[Envio]:
        """Obtiene envíos asignados a un transportista"""
        envios = [
            deepcopy(envio)
            for envio in self._envios.values()
            if envio.transportista_asignado and 
               envio.transportista_asignado.transportista_id == transportista_id
        ]
        return envios
    
    def eliminar(self, envio_id: str) -> bool:
        """Elimina un envío"""
        if envio_id in self._envios:
            del self._envios[envio_id]
            return True
        return False
    
    def existe(self, envio_id: str) -> bool:
        """Verifica si existe un envío"""
        return envio_id in self._envios
    
    def limpiar(self):
        """Limpia todos los envíos (útil para testing)"""
        self._envios.clear()
    
    def contar(self) -> int:
        """Retorna el número total de envíos"""
        return len(self._envios)
