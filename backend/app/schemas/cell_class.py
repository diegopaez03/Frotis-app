"""
schemas/cell_class.py
---------------------
Schema de respuesta del catálogo de clases celulares.
"""

from pydantic import BaseModel, Field


class CellClassResponse(BaseModel):
    id: int = Field(..., description="Identificador de la clase celular.")
    nombre: str = Field(..., description="Nombre canónico de la clase celular.")

    model_config = {"from_attributes": True}
