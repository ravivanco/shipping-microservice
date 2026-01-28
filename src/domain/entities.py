"""
Entidades del dominio - Tienen identidad única y ciclo de vida
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from .value_objects import EstadoEnvio


@dataclass
class EventoSeguimiento:
    """Entidad: Evento en el historial de seguimiento del envío"""
    id: str
    estado: EstadoEnvio
    fecha_hora: datetime
    ubicacion: Optional[str] = None
    descripcion: Optional[str] = None
    responsable: Optional[str] = None
    
    def __eq__(self, other):
        if not isinstance(other, EventoSeguimiento):
            return False
        return self.id == other.id
    
    def __hash__(self):
        return hash(self.id)


@dataclass
class Transportista:
    """Entidad: Información del transportista asignado"""
    transportista_id: str
    nombre: str
    telefono: Optional[str] = None
    vehiculo: Optional[str] = None
    fecha_asignacion: datetime = field(default_factory=datetime.now)
    
    def __eq__(self, other):
        if not isinstance(other, Transportista):
            return False
        return self.transportista_id == other.transportista_id
    
    def __hash__(self):
        return hash(self.transportista_id)
