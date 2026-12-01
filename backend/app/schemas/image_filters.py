"""
schemas/image_filters.py
------------------------
Schema de validación de los filtros configurables que el usuario aplica
a la imagen antes del análisis. Se recibe como campos de formulario
multipart junto con el archivo de imagen.
"""

from pydantic import BaseModel, Field

from app.ml.preprocessing import DEFAULT_FILTERS, ImageFilters


class ImageFiltersForm(BaseModel):
    """Valores de los filtros con sus rangos permitidos."""

    clahe_clip_limit: float = Field(
        default=DEFAULT_FILTERS.clahe_clip_limit,
        ge=0.0,
        le=6.0,
        description="Límite de contraste del CLAHE (0 lo desactiva).",
    )
    clahe_tile_grid_size: int = Field(
        default=DEFAULT_FILTERS.clahe_tile_grid_size,
        ge=2,
        le=16,
        description="Tamaño de la grilla del CLAHE.",
    )
    brightness: int = Field(
        default=DEFAULT_FILTERS.brightness,
        ge=-100,
        le=100,
        description="Desplazamiento de brillo.",
    )
    contrast: float = Field(
        default=DEFAULT_FILTERS.contrast,
        ge=0.5,
        le=2.0,
        description="Factor de contraste.",
    )
    saturation: float = Field(
        default=DEFAULT_FILTERS.saturation,
        ge=0.0,
        le=2.0,
        description="Factor de saturación.",
    )

    def to_filters(self) -> ImageFilters:
        return ImageFilters(**self.model_dump())
