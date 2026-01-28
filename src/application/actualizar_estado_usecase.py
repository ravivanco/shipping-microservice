"""
Caso de Uso: Actualizar estado de un envío
"""
from ..domain.repositories import IEnvioRepository
from ..domain.exceptions import EnvioNoEncontrado, EstadoInvalido, DatosInvalidos
from ..domain.value_objects import EstadoEnvio
from .dtos import ActualizarEstadoDTO, EnvioResponseDTO
from .crear_envio_usecase import CrearEnvioUseCase


class ActualizarEstadoEnvioUseCase:
    """Caso de uso para actualizar el estado de un envío"""
    
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute(self, dto: ActualizarEstadoDTO) -> EnvioResponseDTO:
        """Ejecuta el caso de uso"""
        # Obtener envío
        envio = self.envio_repository.obtener_por_id(dto.envio_id)
        if not envio:
            raise EnvioNoEncontrado(dto.envio_id)
        
        # Mapear estado
        estados_map = {
            "pendiente": EstadoEnvio.PENDIENTE,
            "en_preparacion": EstadoEnvio.EN_PREPARACION,
            "en_transito": EstadoEnvio.EN_TRANSITO,
            "en_reparto": EstadoEnvio.EN_REPARTO,
            "entregado": EstadoEnvio.ENTREGADO,
            "devuelto": EstadoEnvio.DEVUELTO,
            "cancelado": EstadoEnvio.CANCELADO
        }
        
        nuevo_estado = estados_map.get(dto.nuevo_estado.lower())
        if not nuevo_estado:
            raise DatosInvalidos(f"Estado inválido: {dto.nuevo_estado}")
        
        try:
            # Aplicar transición de estado según lógica de negocio
            if nuevo_estado == EstadoEnvio.EN_PREPARACION:
                envio.iniciar_preparacion()
            
            elif nuevo_estado == EstadoEnvio.EN_TRANSITO:
                envio.iniciar_transito()
            
            elif nuevo_estado == EstadoEnvio.EN_REPARTO:
                ubicacion = dto.ubicacion or envio.direccion_destino.ciudad
                envio.marcar_en_reparto(ubicacion)
            
            elif nuevo_estado == EstadoEnvio.ENTREGADO:
                envio.marcar_entregado(dto.nombre_receptor)
            
            elif nuevo_estado == EstadoEnvio.DEVUELTO:
                motivo = dto.motivo or "No especificado"
                envio.marcar_devuelto(motivo)
            
            elif nuevo_estado == EstadoEnvio.CANCELADO:
                motivo = dto.motivo or "No especificado"
                envio.cancelar_envio(motivo)
            
            else:
                # Actualizar ubicación si se proporciona
                if dto.ubicacion:
                    envio.actualizar_ubicacion(dto.ubicacion, dto.descripcion)
            
            # Guardar cambios
            envio_actualizado = self.envio_repository.guardar(envio)
            
            # Retornar DTO
            return CrearEnvioUseCase(self.envio_repository)._mapear_a_response_dto(envio_actualizado)
            
        except ValueError as e:
            raise EstadoInvalido(str(e))
