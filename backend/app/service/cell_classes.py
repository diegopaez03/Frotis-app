"""
service/cell_classes.py
-----------------------
Acceso al catálogo de clases celulares (`clases_celulas`).

El catálogo debe contener todas las clases que detecta el modelo, ya que
tanto las detecciones como las correcciones del bioquímico lo referencian.
"""

from sqlalchemy.orm import Session

from app.ml.predictor import class_names
from app.models.clases_celulas import ClaseCelula


def ensure_cell_classes_seeded(db: Session) -> dict[str, int]:
    """
    Garantiza que las clases del modelo existan en la tabla `clases_celulas`.
    Retorna un diccionario mapeando el nombre canónico de la clase a su ID primario.
    """
    class_map = {c.nombre: c.id for c in db.query(ClaseCelula).all()}

    missing_classes = [name for name in class_names if name not in class_map]
    if missing_classes:
        db.add_all(ClaseCelula(nombre=name) for name in missing_classes)
        db.commit()
        class_map = {c.nombre: c.id for c in db.query(ClaseCelula).all()}

    return class_map


def list_active_cell_classes(db: Session) -> list[ClaseCelula]:
    """Retorna las clases celulares activas (sin baja lógica) ordenadas por nombre."""
    ensure_cell_classes_seeded(db)
    return (
        db.query(ClaseCelula)
        .filter(ClaseCelula.fechaBaja.is_(None))
        .order_by(ClaseCelula.nombre)
        .all()
    )
