"""
Caso de Uso: Listar envíos con filtros
"""
from typing import List, Optional

from ..domain.repositories import IEnvioRepository
from ..domain.value_objects import EstadoEnvio
from .dtos import EnvioResponseDTO
from .crear_envio_usecase import CrearEnvioUseCase


class ListarEnviosUseCase:
    """Caso de uso para listar envíos con filtros opcionales"""
    
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute(
        self,
        estado: Optional[str] = None,
        pedido_id: Optional[str] = None,
        transportista_id: Optional[str] = None
    ) -> List[EnvioResponseDTO]:
        """Ejecuta el caso de uso con filtros opcionales"""
        
        if pedido_id:
            envios = self.envio_repository.obtener_por_pedido(pedido_id)
        elif estado:
            estado_enum = self._mapear_estado(estado)
            envios = self.envio_repository.obtener_por_estado(estado_enum)
        elif transportista_id:
            envios = self.envio_repository.obtener_por_transportista(transportista_id)
        else:
            envios = self.envio_repository.obtener_todos()
        
        # Mapear a DTOs
        mapper = CrearEnvioUseCase(self.envio_repository)
        return [mapper._mapear_a_response_dto(envio) for envio in envios]
    
    def _mapear_estado(self, estado: str) -> EstadoEnvio:
        """Mapea string a enum EstadoEnvio"""
        estados_map = {
            "pendiente": EstadoEnvio.PENDIENTE,
            "en_preparacion": EstadoEnvio.EN_PREPARACION,
            "en_transito": EstadoEnvio.EN_TRANSITO,
            "en_reparto": EstadoEnvio.EN_REPARTO,
            "entregado": EstadoEnvio.ENTREGADO,
            "devuelto": EstadoEnvio.DEVUELTO,
            "cancelado": EstadoEnvio.CANCELADO
        }
        return estados_map.get(estado.lower(), EstadoEnvio.PENDIENTE)
