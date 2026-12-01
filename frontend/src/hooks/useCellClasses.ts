/**
 * hooks/useCellClasses.ts
 * ------------------------
 * Carga el catálogo de clases celulares desde el backend.
 */

import { useEffect, useState } from 'react';
import { cellClassesAPI } from '../services/api';
import type { ApiError } from '../types/api';

export interface CellClassesState {
  /** Nombres de las clases celulares activas; vacío mientras carga */
  classNames: string[];
  error: string | null;
}

export function useCellClasses(): CellClassesState {
  const [state, setState] = useState<CellClassesState>({ classNames: [], error: null });

  useEffect(() => {
    let cancelled = false;

    cellClassesAPI
      .getAll()
      .then((classes) => {
        if (!cancelled) setState({ classNames: classes.map((c) => c.nombre), error: null });
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        const message = (err as Partial<ApiError>).message ?? 'No se pudieron cargar las clases celulares.';
        setState({ classNames: [], error: message });
      });

    return () => { cancelled = true; };
  }, []);

  return state;
}
