"""
ml/preprocessing.py
--------------------
Pipeline de preprocesamiento de imágenes de frotis sanguíneo con OpenCV.

Pasos aplicados:
  1. Decodificación desde bytes crudos.
  2. Recorte del borde negro circular del microscopio (bounding rect del
     contorno de mayor área).
  3. Normalización de iluminación mediante CLAHE sobre el canal L del
     espacio de color LAB (preserva los colores de la tinción de Giemsa).
  4. Ajustes finos configurables por el usuario: brillo, contraste y saturación.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class ImageFilters:
    """
    Parámetros configurables del pipeline de filtros.

    Los valores por defecto reproducen el preprocesamiento estándar
    (CLAHE con clipLimit=2.0 y grilla 8x8, sin ajustes adicionales).

    Attributes
    ----------
    clahe_clip_limit : float
        Límite de contraste del CLAHE. ``0`` desactiva la ecualización.
    clahe_tile_grid_size : int
        Tamaño (en celdas) de la grilla cuadrada usada por CLAHE.
    brightness : int
        Desplazamiento de brillo sumado a cada píxel (-100 a 100).
    contrast : float
        Factor multiplicativo de contraste (1.0 = sin cambios).
    saturation : float
        Factor multiplicativo de saturación (1.0 = sin cambios).
    """

    clahe_clip_limit: float = 2.0
    clahe_tile_grid_size: int = 8
    brightness: int = 0
    contrast: float = 1.0
    saturation: float = 1.0


DEFAULT_FILTERS = ImageFilters()

# Fracción mínima del área de la imagen que debe ocupar el contorno del campo
# del microscopio para recortarlo; evita recortar una célula grande en imágenes
# que ya vienen sin borde.
_MIN_FIELD_AREA_RATIO = 0.15


def preprocess_blood_smear(
    image_bytes: bytes,
    filters: ImageFilters = DEFAULT_FILTERS,
) -> np.ndarray:
    """
    Decodifica la imagen, recorta el borde del microscopio y aplica los filtros.

    Raises
    ------
    ValueError
        Si los bytes no pueden decodificarse como imagen.
    """
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("Error al decodificar la imagen")

    return apply_filters(crop_microscope_field(img), filters)


def crop_microscope_field(img: np.ndarray) -> np.ndarray:
    """Recorta el campo circular del microscopio y blanquea el borde negro."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Desenfoque fuerte para difuminar las células y el ruido del borde
    blurred = cv2.GaussianBlur(gray, (21, 21), 0)

    # Umbral de Otsu: calcula el valor de corte automáticamente
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Suavizar los bordes del círculo y rellenar pequeños huecos
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return img

    largest_contour = max(contours, key=cv2.contourArea)
    img_area = img.shape[0] * img.shape[1]
    if cv2.contourArea(largest_contour) <= img_area * _MIN_FIELD_AREA_RATIO:
        return img

    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [largest_contour], -1, 255, thickness=cv2.FILLED)

    white_bg = np.full(img.shape, 255, dtype=np.uint8)
    foreground = cv2.bitwise_and(img, img, mask=mask)
    background = cv2.bitwise_and(white_bg, white_bg, mask=cv2.bitwise_not(mask))
    img_masked = cv2.add(foreground, background)

    x, y, w, h = cv2.boundingRect(largest_contour)
    return img_masked[y:y + h, x:x + w]


def apply_filters(img: np.ndarray, filters: ImageFilters) -> np.ndarray:
    """Aplica CLAHE y los ajustes de brillo, contraste y saturación."""
    result = _apply_clahe(img, filters.clahe_clip_limit, filters.clahe_tile_grid_size)
    result = _adjust_brightness_contrast(result, filters.brightness, filters.contrast)
    return _adjust_saturation(result, filters.saturation)


def _apply_clahe(img: np.ndarray, clip_limit: float, tile_grid_size: int) -> np.ndarray:
    if clip_limit <= 0:
        return img

    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_grid_size, tile_grid_size))
    equalized = cv2.merge((clahe.apply(l), a, b))

    return cv2.cvtColor(equalized, cv2.COLOR_LAB2BGR)


def _adjust_brightness_contrast(img: np.ndarray, brightness: int, contrast: float) -> np.ndarray:
    if brightness == 0 and contrast == 1.0:
        return img

    # El contraste se escala alrededor del gris medio para no oscurecer la imagen
    beta = brightness + 128 * (1 - contrast)
    return cv2.convertScaleAbs(img, alpha=contrast, beta=beta)


def _adjust_saturation(img: np.ndarray, saturation: float) -> np.ndarray:
    if saturation == 1.0:
        return img

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * saturation, 0, 255)

    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
