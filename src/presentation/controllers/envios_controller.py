"""
Controlador REST para gestión de envíos
"""
from flask import Blueprint, request, jsonify
import logging

from ...application.crear_envio_usecase import CrearEnvioUseCase
from ...application.consultar_seguimiento_usecase import ConsultarSeguimientoUseCase
from ...application.actualizar_estado_usecase import ActualizarEstadoEnvioUseCase
from ...application.asignar_transportista_usecase import AsignarTransportistaUseCase
from ...application.listar_envios_usecase import ListarEnviosUseCase
from ...application.dtos import (
    CrearEnvioDTO, ActualizarEstadoDTO, AsignarTransportistaDTO
)
from ...domain.exceptions import (
    EnvioNoEncontrado, EstadoInvalido, DatosInvalidos
)


logger = logging.getLogger(__name__)

# Crear Blueprint
envios_bp = Blueprint('envios', __name__, url_prefix='/api/envios')


def create_envios_routes(
    crear_envio_usecase: CrearEnvioUseCase,
    consultar_seguimiento_usecase: ConsultarSeguimientoUseCase,
    actualizar_estado_usecase: ActualizarEstadoEnvioUseCase,
    asignar_transportista_usecase: AsignarTransportistaUseCase,
    listar_envios_usecase: ListarEnviosUseCase
):
    """Factory para crear las rutas con las dependencias inyectadas"""
    
    @envios_bp.route('/', methods=['POST'])
    def crear_envio():
        """POST /api/envios/ - Crear nuevo envío"""
        try:
            data = request.get_json()
            
            dto = CrearEnvioDTO(
                pedido_id=data['pedido_id'],
                origen_calle=data['origen']['calle'],
                origen_numero=data['origen']['numero'],
                origen_ciudad=data['origen']['ciudad'],
                origen_codigo_postal=data['origen']['codigo_postal'],
                origen_provincia=data['origen']['provincia'],
                origen_pais=data['origen']['pais'],
                destino_calle=data['destino']['calle'],
                destino_numero=data['destino']['numero'],
                destino_ciudad=data['destino']['ciudad'],
                destino_codigo_postal=data['destino']['codigo_postal'],
                destino_provincia=data['destino']['provincia'],
                destino_pais=data['destino']['pais'],
                destino_referencia=data['destino'].get('referencia'),
                destinatario_nombre=data['destinatario']['nombre'],
                destinatario_telefono=data['destinatario']['telefono'],
                destinatario_email=data['destinatario'].get('email'),
                peso_kg=data.get('peso_kg', 1.0),
                alto_cm=data.get('alto_cm', 10.0),
                ancho_cm=data.get('ancho_cm', 10.0),
                largo_cm=data.get('largo_cm', 10.0),
                tipo_envio=data.get('tipo_envio', 'estandar'),
                observaciones=data.get('observaciones'),
                requiere_firma=data.get('requiere_firma', False),
                numero_orden=data.get('numero_orden')
            )
            
            result = crear_envio_usecase.execute(dto)
            
            return jsonify({
                "success": True,
                "data": {
                    "envio_id": result.envio_id,
                    "codigo_seguimiento": result.codigo_seguimiento,
                    "pedido_id": result.pedido_id,
                    "estado": result.estado,
                    "tipo_envio": result.tipo_envio,
                    "direccion_destino": result.direccion_destino,
                    "destinatario": result.destinatario,
                    "fecha_creacion": result.fecha_creacion,
                    "fecha_estimada_entrega": result.fecha_estimada_entrega,
                    "costo_estimado": result.costo_estimado,
                    "observaciones": result.observaciones
                },
                "message": "Envío creado exitosamente"
            }), 201
            
        except DatosInvalidos as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except KeyError as e:
            return jsonify({"success": False, "error": f"Campo requerido faltante: {str(e)}"}), 400
        except Exception as e:
            logger.error(f"Error creando envío: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    
    @envios_bp.route('/', methods=['GET'])
    def listar_envios():
        """GET /api/envios/ - Listar envíos con filtros opcionales"""
        try:
            estado = request.args.get('estado')
            pedido_id = request.args.get('pedido_id')
            transportista_id = request.args.get('transportista_id')
            
            envios = listar_envios_usecase.execute(
                estado=estado,
                pedido_id=pedido_id,
                transportista_id=transportista_id
            )
            
            return jsonify({
                "success": True,
                "data": [
                    {
                        "envio_id": envio.envio_id,
                        "codigo_seguimiento": envio.codigo_seguimiento,
                        "pedido_id": envio.pedido_id,
                        "estado": envio.estado,
                        "tipo_envio": envio.tipo_envio,
                        "destinatario": envio.destinatario,
                        "direccion_destino": envio.direccion_destino,
                        "fecha_creacion": envio.fecha_creacion,
                        "fecha_estimada_entrega": envio.fecha_estimada_entrega,
                        "transportista": envio.transportista,
                        "ubicacion_actual": envio.ubicacion_actual,
                        "esta_retrasado": envio.esta_retrasado
                    }
                    for envio in envios
                ],
                "count": len(envios)
            }), 200
            
        except Exception as e:
            logger.error(f"Error listando envíos: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    
    @envios_bp.route('/<envio_id>', methods=['GET'])
    def obtener_envio(envio_id: str):
        """GET /api/envios/{envio_id} - Obtener envío por ID"""
        try:
            seguimiento = consultar_seguimiento_usecase.execute_por_id(envio_id)
            
            return jsonify({
                "success": True,
                "data": {
                    "envio_id": seguimiento.envio_id,
                    "codigo_seguimiento": seguimiento.codigo_seguimiento,
                    "estado_actual": seguimiento.estado_actual,
                    "ubicacion_actual": seguimiento.ubicacion_actual,
                    "destinatario": seguimiento.destinatario,
                    "direccion_destino": seguimiento.direccion_destino,
                    "fecha_estimada_entrega": seguimiento.fecha_estimada_entrega,
                    "historial": [
                        {
                            "estado": evento.estado,
                            "fecha_hora": evento.fecha_hora,
                            "ubicacion": evento.ubicacion,
                            "descripcion": evento.descripcion,
                            "responsable": evento.responsable
                        }
                        for evento in seguimiento.historial
                    ]
                }
            }), 200
            
        except EnvioNoEncontrado as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except Exception as e:
            logger.error(f"Error obteniendo envío: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    
    @envios_bp.route('/seguimiento/<codigo>', methods=['GET'])
    def consultar_seguimiento(codigo: str):
        """GET /api/envios/seguimiento/{codigo} - Consultar seguimiento por código"""
        try:
            seguimiento = consultar_seguimiento_usecase.execute_por_codigo(codigo)
            
            return jsonify({
                "success": True,
                "data": {
                    "envio_id": seguimiento.envio_id,
                    "codigo_seguimiento": seguimiento.codigo_seguimiento,
                    "estado_actual": seguimiento.estado_actual,
                    "ubicacion_actual": seguimiento.ubicacion_actual,
                    "destinatario": seguimiento.destinatario,
                    "direccion_destino": seguimiento.direccion_destino,
                    "fecha_estimada_entrega": seguimiento.fecha_estimada_entrega,
                    "historial": [
                        {
                            "estado": evento.estado,
                            "fecha_hora": evento.fecha_hora,
                            "ubicacion": evento.ubicacion,
                            "descripcion": evento.descripcion,
                            "responsable": evento.responsable
                        }
                        for evento in seguimiento.historial
                    ]
                }
            }), 200
            
        except EnvioNoEncontrado as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except Exception as e:
            logger.error(f"Error consultando seguimiento: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    
    @envios_bp.route('/<envio_id>/estado', methods=['PUT'])
    def actualizar_estado(envio_id: str):
        """PUT /api/envios/{envio_id}/estado - Actualizar estado del envío"""
        try:
            data = request.get_json()
            
            dto = ActualizarEstadoDTO(
                envio_id=envio_id,
                nuevo_estado=data['estado'],
                ubicacion=data.get('ubicacion'),
                descripcion=data.get('descripcion'),
                nombre_receptor=data.get('nombre_receptor'),
                motivo=data.get('motivo')
            )
            
            result = actualizar_estado_usecase.execute(dto)
            
            return jsonify({
                "success": True,
                "data": {
                    "envio_id": result.envio_id,
                    "codigo_seguimiento": result.codigo_seguimiento,
                    "estado": result.estado,
                    "ubicacion_actual": result.ubicacion_actual
                },
                "message": "Estado actualizado exitosamente"
            }), 200
            
        except EnvioNoEncontrado as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except EstadoInvalido as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except DatosInvalidos as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except KeyError as e:
            return jsonify({"success": False, "error": f"Campo requerido: {str(e)}"}), 400
        except Exception as e:
            logger.error(f"Error actualizando estado: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    
    @envios_bp.route('/<envio_id>/transportista', methods=['POST'])
    def asignar_transportista(envio_id: str):
        """POST /api/envios/{envio_id}/transportista - Asignar transportista"""
        try:
            data = request.get_json()
            
            dto = AsignarTransportistaDTO(
                envio_id=envio_id,
                transportista_id=data['transportista_id'],
                transportista_nombre=data['transportista_nombre'],
                transportista_telefono=data.get('transportista_telefono'),
                transportista_vehiculo=data.get('transportista_vehiculo')
            )
            
            result = asignar_transportista_usecase.execute(dto)
            
            return jsonify({
                "success": True,
                "data": {
                    "envio_id": result.envio_id,
                    "transportista": result.transportista
                },
                "message": "Transportista asignado exitosamente"
            }), 200
            
        except EnvioNoEncontrado as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except EstadoInvalido as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except KeyError as e:
            return jsonify({"success": False, "error": f"Campo requerido: {str(e)}"}), 400
        except Exception as e:
            logger.error(f"Error asignando transportista: {str(e)}")
            return jsonify({"success": False, "error": "Error interno del servidor"}), 500
    
    return envios_bp
