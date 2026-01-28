"""
Caso de Uso: Crear un nuevo envío
"""
from datetime import datetime, timedelta
import uuid

from ..domain.aggregates import Envio
from ..domain.value_objects import (
    Direccion, Dimensiones, DatosDestinatario, 
    CodigoSeguimiento, InformacionPedido, TipoEnvio, EstadoEnvio
)
from ..domain.repositories import IEnvioRepository
from ..domain.exceptions import DatosInvalidos
from .dtos import CrearEnvioDTO, EnvioResponseDTO


class CrearEnvioUseCase:
    """Caso de uso para crear un nuevo envío"""
    
    def __init__(self, envio_repository: IEnvioRepository):
        self.envio_repository = envio_repository
    
    def execute(self, dto: CrearEnvioDTO) -> EnvioResponseDTO:
        """Ejecuta el caso de uso"""
        try:
            # Crear value objects
            direccion_origen = Direccion(
                calle=dto.origen_calle,
                numero=dto.origen_numero,
                ciudad=dto.origen_ciudad,
                codigo_postal=dto.origen_codigo_postal,
                provincia=dto.origen_provincia,
                pais=dto.origen_pais
            )
            
            direccion_destino = Direccion(
                calle=dto.destino_calle,
                numero=dto.destino_numero,
                ciudad=dto.destino_ciudad,
                codigo_postal=dto.destino_codigo_postal,
                provincia=dto.destino_provincia,
                pais=dto.destino_pais,
                referencia=dto.destino_referencia
            )
            
            dimensiones = Dimensiones(
                peso_kg=dto.peso_kg,
                alto_cm=dto.alto_cm,
                ancho_cm=dto.ancho_cm,
                largo_cm=dto.largo_cm
            )
            
            destinatario = DatosDestinatario(
                nombre_completo=dto.destinatario_nombre,
                telefono=dto.destinatario_telefono,
                email=dto.destinatario_email
            )
            
            # Generar código de seguimiento único
            codigo_seguimiento = CodigoSeguimiento(
                valor=f"ENV-{uuid.uuid4().hex[:12].upper()}"
            )
            
            info_pedido = InformacionPedido(
                pedido_id=dto.pedido_id,
                numero_orden=dto.numero_orden
            )
            
            # Mapear tipo de envío
            tipo_envio_map = {
                "estandar": TipoEnvio.ESTANDAR,
                "express": TipoEnvio.EXPRESS,
                "prioritario": TipoEnvio.PRIORITARIO
            }
            tipo_envio = tipo_envio_map.get(dto.tipo_envio.lower(), TipoEnvio.ESTANDAR)
            
            # Calcular fecha estimada de entrega
            dias_entrega = {
                TipoEnvio.ESTANDAR: 5,
                TipoEnvio.EXPRESS: 2,
                TipoEnvio.PRIORITARIO: 1
            }
            fecha_estimada = datetime.now() + timedelta(days=dias_entrega[tipo_envio])
            
            # Crear agregado Envio
            envio = Envio(
                envio_id=str(uuid.uuid4()),
                codigo_seguimiento=codigo_seguimiento,
                informacion_pedido=info_pedido,
                direccion_origen=direccion_origen,
                direccion_destino=direccion_destino,
                destinatario=destinatario,
                dimensiones=dimensiones,
                tipo_envio=tipo_envio,
                fecha_estimada_entrega=fecha_estimada,
                observaciones=dto.observaciones,
                requiere_firma=dto.requiere_firma
            )
            
            # Guardar en repositorio
            envio_guardado = self.envio_repository.guardar(envio)
            
            # Retornar DTO de respuesta
            return self._mapear_a_response_dto(envio_guardado)
            
        except ValueError as e:
            raise DatosInvalidos(str(e))
    
    def _mapear_a_response_dto(self, envio: Envio) -> EnvioResponseDTO:
        """Mapea el agregado a DTO de respuesta"""
        return EnvioResponseDTO(
            envio_id=envio.envio_id,
            codigo_seguimiento=str(envio.codigo_seguimiento),
            pedido_id=envio.informacion_pedido.pedido_id,
            estado=envio.estado.value,
            tipo_envio=envio.tipo_envio.value,
            direccion_destino=envio.direccion_destino.direccion_completa(),
            destinatario=envio.destinatario.nombre_completo,
            fecha_creacion=envio.fecha_creacion.isoformat(),
            fecha_estimada_entrega=envio.fecha_estimada_entrega.isoformat() if envio.fecha_estimada_entrega else None,
            fecha_entrega_real=envio.fecha_entrega_real.isoformat() if envio.fecha_entrega_real else None,
            transportista={
                "id": envio.transportista_asignado.transportista_id,
                "nombre": envio.transportista_asignado.nombre
            } if envio.transportista_asignado else None,
            costo_estimado=envio.calcular_costo_estimado(),
            ubicacion_actual=envio.obtener_ubicacion_actual(),
            esta_retrasado=envio.esta_retrasado(),
            observaciones=envio.observaciones
        )
