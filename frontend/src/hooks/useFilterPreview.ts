/**
 * hooks/useFilterPreview.ts
 * --------------------------
 * Obtiene del backend la previsualización de una imagen con los filtros
 * aplicados. Las peticiones se agrupan con debounce mientras el usuario
 * mueve los sliders y las respuestas obsoletas se descartan.
 */

import { useEffect, useRef, useState } from 'react';
import { analysisAPI } from '../services/api';
import type { ApiError, ImageFilters } from '../types/api';

export const PREVIEW_DEBOUNCE_MS = 300;

interface PreviewState {
  sourceFile: File | null;
  url: string | null;
  isLoading: boolean;
  error: string | null;
}

export interface FilterPreview {
  /** Object URL de la imagen filtrada, o null si aún no está disponible */
  previewUrl: string | null;
  isLoading: boolean;
  error: string | null;
}

const INITIAL_STATE: PreviewState = { sourceFile: null, url: null, isLoading: false, error: null };

export function useFilterPreview(
  imageFile: File | null,
  filters: ImageFilters,
  debounceMs = PREVIEW_DEBOUNCE_MS
): FilterPreview {
  const [state, setState] = useState<PreviewState>(INITIAL_STATE);
  const objectUrlRef = useRef<string | null>(null);

  useEffect(() => {
    if (!imageFile) return;

    const controller = new AbortController();

    const timer = setTimeout(async () => {
      setState((prev) => ({ ...prev, isLoading: true, error: null }));
      try {
        const blob = await analysisAPI.previewFilters(imageFile, filters, controller.signal);
        if (controller.signal.aborted) return;

        replaceObjectUrl(objectUrlRef, URL.createObjectURL(blob));
        setState({ sourceFile: imageFile, url: objectUrlRef.current, isLoading: false, error: null });
      } catch (err) {
        if (controller.signal.aborted) return;
        const message = (err as Partial<ApiError>).message ?? 'No se pudo generar la vista previa.';
        setState((prev) => ({ ...prev, isLoading: false, error: message }));
      }
    }, debounceMs);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [imageFile, filters, debounceMs]);

  useEffect(() => () => replaceObjectUrl(objectUrlRef, null), []);

  const isCurrentFile = imageFile !== null && state.sourceFile === imageFile;

  return {
    previewUrl: isCurrentFile ? state.url : null,
    isLoading: imageFile !== null && state.isLoading,
    error: imageFile !== null ? state.error : null,
  };
}

function replaceObjectUrl(ref: { current: string | null }, nextUrl: string | null): void {
  if (ref.current) URL.revokeObjectURL(ref.current);
  ref.current = nextUrl;
}
