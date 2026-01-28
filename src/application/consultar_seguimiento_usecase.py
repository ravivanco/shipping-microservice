"""
Caso de Uso: Consultar seguimiento de un envío
"""
from typing import Optional

from ..domain.repositories import IEnvioRepository
from ..domain.exceptions import EnvioNoEncontrado
from .dtos import SeguimientoResponseDTO, EventoSeguimientoDTO


class ConsultarSeguimientoUseCase:
    """Caso de uso para consultar el seguimiento de un envío"""
    
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute_por_codigo(self, codigo_seguimiento: str) -> SeguimientoResponseDTO:
        """Consulta seguimiento por código de seguimiento"""
        envio = self.envio_repository.obtener_por_codigo_seguimiento(codigo_seguimiento)
        
        if not envio:
            raise EnvioNoEncontrado(codigo_seguimiento)
        
        return self._mapear_a_seguimiento_dto(envio)
    
    def execute_por_id(self, envio_id: str) -> SeguimientoResponseDTO:
        """Consulta seguimiento por ID de envío"""
        envio = self.envio_repository.obtener_por_id(envio_id)
        
        if not envio:
            raise EnvioNoEncontrado(envio_id)
        
        return self._mapear_a_seguimiento_dto(envio)
    
    def _mapear_a_seguimiento_dto(self, envio) -> SeguimientoResponseDTO:
        """Mapea el envío a DTO de seguimiento"""
        historial = [
            EventoSeguimientoDTO(
                estado=evento.estado.value,
                fecha_hora=evento.fecha_hora.isoformat(),
                ubicacion=evento.ubicacion,
                descripcion=evento.descripcion,
                responsable=evento.responsable
            )
            for evento in envio.historial_eventos
        ]
        
        return SeguimientoResponseDTO(
            envio_id=envio.envio_id,
            codigo_seguimiento=str(envio.codigo_seguimiento),
            estado_actual=envio.estado.value,
            ubicacion_actual=envio.obtener_ubicacion_actual(),
            destinatario=envio.destinatario.nombre_completo,
            direccion_destino=envio.direccion_destino.direccion_completa(),
            fecha_estimada_entrega=envio.fecha_estimada_entrega.isoformat() if envio.fecha_estimada_entrega else None,
            historial=historial
        )
