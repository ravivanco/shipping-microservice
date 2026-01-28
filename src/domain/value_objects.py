"""
Value Objects - Objetos Valor inmutables del dominio de Envíos
Según DDD, encapsulan lógica de negocio y no tienen identidad propia
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from enum import Enum


class EstadoEnvio(Enum):
    """Estados posibles de un envío"""
    PENDIENTE = "pendiente"
    EN_PREPARACION = "en_preparacion"
    EN_TRANSITO = "en_transito"
    EN_REPARTO = "en_reparto"
    ENTREGADO = "entregado"
    DEVUELTO = "devuelto"
    CANCELADO = "cancelado"


class TipoEnvio(Enum):
    """Tipos de envío disponibles"""
    ESTANDAR = "estandar"
    EXPRESS = "express"
    PRIORITARIO = "prioritario"


@dataclass(frozen=True)
class Direccion:
    """Value Object: Dirección de envío"""
    calle: str
    numero: str
    ciudad: str
    codigo_postal: str
    provincia: str
    pais: str
    referencia: Optional[str] = None
    
    def __post_init__(self):
        if not self.calle or not self.ciudad:
            raise ValueError("Calle y ciudad son obligatorios")
        if len(self.codigo_postal) < 4:
            raise ValueError("Código postal inválido")
    
    def direccion_completa(self) -> str:
        """Retorna la dirección en formato texto"""
        ref = f" ({self.referencia})" if self.referencia else ""
        return f"{self.calle} {self.numero}, {self.codigo_postal} {self.ciudad}, {self.provincia}, {self.pais}{ref}"


@dataclass(frozen=True)
class Dimensiones:
    """Value Object: Dimensiones del paquete"""
    peso_kg: float
    alto_cm: float
    ancho_cm: float
    largo_cm: float
    
    def __post_init__(self):
        if self.peso_kg <= 0 or self.alto_cm <= 0 or self.ancho_cm <= 0 or self.largo_cm <= 0:
            raise ValueError("Las dimensiones deben ser positivas")
        if self.peso_kg > 100:
            raise ValueError("El peso máximo permitido es 100kg")
    
    def volumen_m3(self) -> float:
        """Calcula el volumen en metros cúbicos"""
        return (self.alto_cm * self.ancho_cm * self.largo_cm) / 1000000
    
    def es_paquete_grande(self) -> bool:
        """Determina si es un paquete grande"""
        return self.volumen_m3() > 0.5 or self.peso_kg > 30


@dataclass(frozen=True)
class DatosDestinatario:
    """Value Object: Información del destinatario"""
    nombre_completo: str
    telefono: str
    email: Optional[str] = None
    
    def __post_init__(self):
        if not self.nombre_completo or len(self.nombre_completo) < 3:
            raise ValueError("Nombre del destinatario inválido")
        if not self.telefono or len(self.telefono) < 9:
            raise ValueError("Teléfono inválido")


@dataclass(frozen=True)
class CodigoSeguimiento:
    """Value Object: Código único de seguimiento"""
    valor: str
    
    def __post_init__(self):
        if not self.valor or len(self.valor) < 10:
            raise ValueError("Código de seguimiento inválido")
    
    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True)
class InformacionPedido:
    """Value Object: Referencia al pedido externo"""
    pedido_id: str
    numero_orden: Optional[str] = None
    
    def __post_init__(self):
        if not self.pedido_id:
            raise ValueError("ID del pedido es obligatorio")
