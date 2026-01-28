"""
Excepciones del Dominio
"""


class DomainException(Exception):
    """Excepción base del dominio"""
    pass


class EnvioNoEncontrado(DomainException):
    """El envío solicitado no existe"""
    def __init__(self, envio_id: str):
        super().__init__(f"Envío no encontrado: {envio_id}")
        self.envio_id = envio_id


class EstadoInvalido(DomainException):
    """Operación no permitida en el estado actual"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje)


class DatosInvalidos(DomainException):
    """Datos de entrada inválidos"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje)


class TransportistaNoAsignado(DomainException):
    """El envío no tiene transportista asignado"""
    def __init__(self, envio_id: str):
        super().__init__(f"El envío {envio_id} no tiene transportista asignado")
