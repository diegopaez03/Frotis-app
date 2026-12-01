"""
test_image_filters.py
---------------------
Tests de la configuración de filtros de imagen previa al análisis:
  - Pipeline de preprocesamiento con filtros configurables.
  - `POST /analyze/preview`: previsualización de los filtros sin persistir.
  - `POST /analyze`: aplicación de los filtros elegidos antes de subir la imagen.
"""

import io

import cloudinary.uploader
import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.ml.preprocessing import ImageFilters, preprocess_blood_smear

PREVIEW_URL = "/analyze/preview"
ANALYZE_URL = "/analyze"
FAKE_CLOUDINARY_URL = "https://res.cloudinary.com/frotis/image/upload/v1/processed.jpg"


# ---------------------------------------------------------------------------
# Helpers y fixtures
# ---------------------------------------------------------------------------

def _make_smear_image() -> np.ndarray:
    """Frotis sintético: fondo claro sin borde de microscopio con tres 'células'."""
    img = np.full((240, 320, 3), (200, 180, 220), dtype=np.uint8)
    for center in [(80, 80), (200, 120), (120, 180)]:
        cv2.circle(img, center, 25, (120, 60, 140), thickness=-1)
    return img


def _encode_png(img: np.ndarray) -> bytes:
    success, buffer = cv2.imencode(".png", img)
    assert success
    return buffer.tobytes()


def _decode(image_bytes: bytes) -> np.ndarray:
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    assert img is not None, "La respuesta no es una imagen válida"
    return img


def _post_image(client: TestClient, url: str, image_bytes: bytes, filters: dict | None = None):
    return client.post(
        url,
        files={"file": ("frotis.png", image_bytes, "image/png")},
        data=filters or {},
    )


@pytest.fixture
def smear_png() -> bytes:
    return _encode_png(_make_smear_image())


@pytest.fixture
def uploaded_images(monkeypatch: pytest.MonkeyPatch) -> list[np.ndarray]:
    """Reemplaza la subida a Cloudinary y captura las imágenes enviadas."""
    captured: list[np.ndarray] = []

    def fake_upload(file: io.BytesIO, **_kwargs) -> dict:
        captured.append(_decode(file.read()))
        return {"secure_url": FAKE_CLOUDINARY_URL}

    monkeypatch.setattr(cloudinary.uploader, "upload", fake_upload)
    return captured


# ---------------------------------------------------------------------------
# Pipeline de preprocesamiento
# ---------------------------------------------------------------------------

def test_neutral_filters_leave_image_unchanged(smear_png: bytes) -> None:
    """
    DADO un frotis sin borde de microscopio,
    CUANDO se desactiva CLAHE y los ajustes quedan en valores neutros,
    ENTONCES la imagen resultante es idéntica a la original.
    """
    neutral = ImageFilters(clahe_clip_limit=0, brightness=0, contrast=1.0, saturation=1.0)

    result = preprocess_blood_smear(smear_png, neutral)

    assert np.array_equal(result, _make_smear_image())


def test_zero_saturation_produces_grayscale_image(smear_png: bytes) -> None:
    """
    DADO un frotis en color,
    CUANDO se configura la saturación en 0,
    ENTONCES los tres canales de color de cada píxel son iguales.
    """
    result = preprocess_blood_smear(smear_png, ImageFilters(saturation=0.0))

    blue, green, red = cv2.split(result)
    assert np.array_equal(blue, green)
    assert np.array_equal(green, red)


# ---------------------------------------------------------------------------
# POST /analyze/preview
# ---------------------------------------------------------------------------

def test_preview_with_default_filters_returns_jpeg(client: TestClient, smear_png: bytes) -> None:
    """
    DADO un frotis recién subido,
    CUANDO se solicita la previsualización sin especificar filtros,
    ENTONCES se retorna HTTP 200 con un JPEG de las mismas dimensiones.
    """
    response = _post_image(client, PREVIEW_URL, smear_png)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert _decode(response.content).shape == (240, 320, 3)


def test_preview_reflects_brightness_adjustment(client: TestClient, smear_png: bytes) -> None:
    """
    DADO un frotis recién subido,
    CUANDO se aumenta el brillo en la previsualización,
    ENTONCES la imagen retornada es más clara que con los filtros por defecto.
    """
    default_preview = _decode(_post_image(client, PREVIEW_URL, smear_png).content)
    brighter_preview = _decode(
        _post_image(client, PREVIEW_URL, smear_png, {"brightness": "40"}).content
    )

    assert brighter_preview.mean() > default_preview.mean() + 10


def test_preview_downscales_large_images(client: TestClient) -> None:
    """
    DADO un frotis de alta resolución,
    CUANDO se solicita la previsualización,
    ENTONCES el lado mayor se reduce a 1280 px manteniendo la proporción.
    """
    large_png = _encode_png(cv2.resize(_make_smear_image(), (2560, 1920)))

    response = _post_image(client, PREVIEW_URL, large_png)

    assert _decode(response.content).shape == (960, 1280, 3)


@pytest.mark.parametrize(
    "invalid_filters",
    [
        {"brightness": "150"},
        {"contrast": "0.1"},
        {"saturation": "-1"},
        {"clahe_clip_limit": "10"},
        {"clahe_tile_grid_size": "1"},
    ],
)
def test_preview_rejects_out_of_range_filters(
    client: TestClient, smear_png: bytes, invalid_filters: dict
) -> None:
    """
    DADO un valor de filtro fuera del rango permitido,
    CUANDO se solicita la previsualización,
    ENTONCES se retorna HTTP 422.
    """
    response = _post_image(client, PREVIEW_URL, smear_png, invalid_filters)

    assert response.status_code == 422


def test_preview_rejects_corrupt_image(client: TestClient) -> None:
    """
    DADO un archivo que no es una imagen,
    CUANDO se solicita la previsualización,
    ENTONCES se retorna HTTP 422.
    """
    response = _post_image(client, PREVIEW_URL, b"esto no es una imagen")

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# POST /analyze
# ---------------------------------------------------------------------------

def test_analyze_uploads_image_with_configured_filters(
    client: TestClient, smear_png: bytes, uploaded_images: list[np.ndarray]
) -> None:
    """
    DADO que el usuario configuró los filtros de la imagen,
    CUANDO presiona aplicar y se envía la imagen a analizar,
    ENTONCES la imagen subida coincide con la previsualización de esos filtros.
    """
    filters = {"brightness": "-30", "contrast": "1.4", "saturation": "0.5"}

    response = _post_image(client, ANALYZE_URL, smear_png, filters)
    preview = _decode(_post_image(client, PREVIEW_URL, smear_png, filters).content)

    assert response.status_code == 200
    assert response.json() == {"cloudinary_url": FAKE_CLOUDINARY_URL}
    assert len(uploaded_images) == 1
    mean_pixel_difference = np.abs(uploaded_images[0].astype(int) - preview.astype(int)).mean()
    assert mean_pixel_difference < 2


def test_analyze_without_filters_uses_defaults(
    client: TestClient, smear_png: bytes, uploaded_images: list[np.ndarray]
) -> None:
    """
    DADO un cliente que no envía filtros,
    CUANDO se analiza la imagen,
    ENTONCES se sube la imagen procesada con los filtros por defecto.
    """
    response = _post_image(client, ANALYZE_URL, smear_png)
    explicit_defaults = {"clahe_clip_limit": "2.0", "clahe_tile_grid_size": "8"}
    default_preview = _decode(_post_image(client, PREVIEW_URL, smear_png, explicit_defaults).content)

    assert response.status_code == 200
    mean_pixel_difference = np.abs(uploaded_images[0].astype(int) - default_preview.astype(int)).mean()
    assert mean_pixel_difference < 2
