"""
Interfaces de Repositorio - Capa de Dominio
Definen contratos sin depender de implementación (Inversión de Dependencias)
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from .aggregates import Envio
from .value_objects import EstadoEnvio


class IEnvioRepository(ABC):
    """Interfaz del repositorio de envíos"""
    
    @abstractmethod
    def guardar(self, envio: Envio) -> Envio:
        """Guarda o actualiza un envío"""
        pass
    
    @abstractmethod
    def obtener_por_id(self, envio_id: str) -> Optional[Envio]:
        """Obtiene un envío por su ID"""
        pass
    
    @abstractmethod
    def obtener_por_codigo_seguimiento(self, codigo: str) -> Optional[Envio]:
        """Obtiene un envío por código de seguimiento"""
        pass
    
    @abstractmethod
    def obtener_por_pedido(self, pedido_id: str) -> List[Envio]:
        """Obtiene todos los envíos de un pedido"""
        pass
    
    @abstractmethod
    def obtener_todos(self) -> List[Envio]:
        """Obtiene todos los envíos"""
        pass
    
    @abstractmethod
    def obtener_por_estado(self, estado: EstadoEnvio) -> List[Envio]:
        """Obtiene envíos filtrados por estado"""
        pass
    
    @abstractmethod
    def obtener_por_transportista(self, transportista_id: str) -> List[Envio]:
        """Obtiene envíos asignados a un transportista"""
        pass
    
    @abstractmethod
    def eliminar(self, envio_id: str) -> bool:
        """Elimina un envío (soft delete o físico)"""
        pass
    
    @abstractmethod
    def existe(self, envio_id: str) -> bool:
        """Verifica si existe un envío"""
        pass
