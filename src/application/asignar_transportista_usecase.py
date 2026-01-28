"""
Caso de Uso: Asignar transportista a un envío
"""
from datetime import datetime

from ..domain.repositories import IEnvioRepository
from ..domain.exceptions import EnvioNoEncontrado, EstadoInvalido
from ..domain.entities import Transportista
from .dtos import AsignarTransportistaDTO, EnvioResponseDTO
from .crear_envio_usecase import CrearEnvioUseCase


class AsignarTransportistaUseCase:
    """Caso de uso para asignar un transportista a un envío"""
    
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute(self, dto: AsignarTransportistaDTO) -> EnvioResponseDTO:
        """Ejecuta el caso de uso"""
        # Obtener envío
        envio = self.envio_repository.obtener_por_id(dto.envio_id)
        if not envio:
            raise EnvioNoEncontrado(dto.envio_id)
        
        try:
            # Crear entidad Transportista
            transportista = Transportista(
                transportista_id=dto.transportista_id,
                nombre=dto.transportista_nombre,
                telefono=dto.transportista_telefono,
                vehiculo=dto.transportista_vehiculo,
                fecha_asignacion=datetime.now()
            )
            
            # Asignar transportista
            envio.asignar_transportista(transportista)
            
            # Guardar cambios
            envio_actualizado = self.envio_repository.guardar(envio)
            
            # Retornar DTO
            return CrearEnvioUseCase(self.envio_repository)._mapear_a_response_dto(envio_actualizado)
            
        except ValueError as e:
            raise EstadoInvalido(str(e))
