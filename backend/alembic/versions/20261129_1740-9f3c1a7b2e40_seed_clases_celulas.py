"""seed clases_celulas

Revision ID: 9f3c1a7b2e40
Revises: 8fd497f72dfb
Create Date: 2026-11-29 17:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "9f3c1a7b2e40"
down_revision: Union[str, Sequence[str], None] = "8fd497f72dfb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Mismos nombres e índices que app.ml.predictor.class_names (dataset RV-PBS).
CLASS_NAMES = (
    "Neutrófilo inmaduro",
    "Basófilo",
    "Blasto",
    "Eosinófilo",
    "Linfocito",
    "Monocito",
    "Neutrófilo",
    "Promielocito",
    "Mielocito",
    "Metamielocito",
)


def upgrade() -> None:
    """Inserta el catálogo de clases si todavía no existe."""
    conn = op.get_bind()
    for name in CLASS_NAMES:
        conn.execute(
            sa.text(
                "INSERT INTO clases_celulas (nombre) "
                "VALUES (:nombre) "
                "ON CONFLICT (nombre) DO NOTHING"
            ),
            {"nombre": name},
        )


def downgrade() -> None:
    """Quita solo las clases de este catálogo."""
    conn = op.get_bind()
    conn.execute(
        sa.text("DELETE FROM clases_celulas WHERE nombre IN :names").bindparams(
            sa.bindparam("names", expanding=True)
        ),
        {"names": list(CLASS_NAMES)},
    )
