"""
cell_classes.py
---------------
Router del catálogo de clases celulares.

Endpoints:
  GET /cell-classes → Clases celulares activas, para elegir en las correcciones.
"""

from typing import List

from fastapi import APIRouter, Depends, status

from app.core.security import get_current_user
from app.database import DbSession
from app.models.usuario import Usuario
from app.schemas.cell_class import CellClassResponse
from app.service.cell_classes import list_active_cell_classes

router = APIRouter(tags=["Clases celulares"])


@router.get(
    "/cell-classes",
    response_model=List[CellClassResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar clases celulares",
    description=(
        "Retorna el catálogo de clases celulares activas, ordenado alfabéticamente. "
        "Son las clases válidas para corregir o agregar detecciones."
    ),
)
def list_cell_classes(
    db: DbSession,
    _current_user: Usuario = Depends(get_current_user),
) -> List[CellClassResponse]:
    return list_active_cell_classes(db)
