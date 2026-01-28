"""
Aplicación Flask - Punto de entrada de la API REST
"""
from flask import Flask, jsonify
from flask_cors import CORS
import logging
import os

from ..infrastructure.persistence.in_memory_repository import InMemoryEnvioRepository
from ..infrastructure.adapters.pedidos_adapter import PedidosMockAdapter
from ..infrastructure.adapters.transportistas_adapter import TransportistasMockAdapter

from ..application.crear_envio_usecase import CrearEnvioUseCase
from ..application.consultar_seguimiento_usecase import ConsultarSeguimientoUseCase
from ..application.actualizar_estado_usecase import ActualizarEstadoEnvioUseCase
from ..application.asignar_transportista_usecase import AsignarTransportistaUseCase
from ..application.listar_envios_usecase import ListarEnviosUseCase

from .controllers.envios_controller import create_envios_routes


# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Factory para crear la aplicación Flask"""
    app = Flask(__name__)
    
    # Configuración
    app.config['JSON_SORT_KEYS'] = False
    app.config['JSON_AS_ASCII'] = False
    
    # Habilitar CORS
    CORS(app)
    
    # ===== INYECCIÓN DE DEPENDENCIAS =====
    
    # Infraestructura
    envio_repository = InMemoryEnvioRepository()
    pedidos_adapter = PedidosMockAdapter()
    transportistas_adapter = TransportistasMockAdapter()
    
    # Casos de uso
    crear_envio_usecase = CrearEnvioUseCase(envio_repository)
    consultar_seguimiento_usecase = ConsultarSeguimientoUseCase(envio_repository)
    actualizar_estado_usecase = ActualizarEstadoEnvioUseCase(envio_repository)
    asignar_transportista_usecase = AsignarTransportistaUseCase(envio_repository)
    listar_envios_usecase = ListarEnviosUseCase(envio_repository)
    
    # ===== REGISTRAR BLUEPRINTS =====
    
    envios_bp = create_envios_routes(
        crear_envio_usecase,
        consultar_seguimiento_usecase,
        actualizar_estado_usecase,
        asignar_transportista_usecase,
        listar_envios_usecase
    )
    app.register_blueprint(envios_bp)
    
    # ===== RUTAS GENERALES =====
    
    @app.route('/')
    def home():
        """Ruta raíz"""
        return jsonify({
            "service": "Shipping Microservice",
            "version": "1.0.0",
            "description": "Microservicio de Gestión de Envíos con Arquitectura Limpia y DDD",
            "endpoints": {
                "health": "/health",
                "envios": "/api/envios",
                "seguimiento": "/api/envios/seguimiento/{codigo}"
            }
        })
    
    @app.route('/health')
    def health():
        """Health check"""
        return jsonify({
            "status": "healthy",
            "service": "shipping-microservice",
            "repository_count": envio_repository.contar()
        })
    
    @app.errorhandler(404)
    def not_found(error):
        """Manejador de error 404"""
        return jsonify({
            "success": False,
            "error": "Recurso no encontrado"
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Manejador de error 500"""
        logger.error(f"Error interno: {str(error)}")
        return jsonify({
            "success": False,
            "error": "Error interno del servidor"
        }), 500
    
    logger.info("Aplicación Flask inicializada correctamente")
    
    return app


# Crear instancia de la aplicación
app = create_app()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
