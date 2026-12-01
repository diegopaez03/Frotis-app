/**
 * constants/imageFilters.ts
 * --------------------------
 * Valores por defecto y rangos de los filtros de imagen.
 * Replica las reglas del schema `ImageFiltersForm` del backend.
 */

import type { ImageFilters } from '../types/api';

export const DEFAULT_IMAGE_FILTERS: Readonly<ImageFilters> = {
  clahe_clip_limit: 2.0,
  clahe_tile_grid_size: 8,
  brightness: 0,
  contrast: 1.0,
  saturation: 1.0,
};

export interface FilterDefinition {
  key: keyof ImageFilters;
  label: string;
  description: string;
  min: number;
  max: number;
  step: number;
  format: (value: number) => string;
}

export const FILTER_DEFINITIONS: readonly FilterDefinition[] = [
  {
    key: 'clahe_clip_limit',
    label: 'Ecualización (CLAHE)',
    description: 'Normaliza la iluminación. 0 la desactiva.',
    min: 0,
    max: 6,
    step: 0.1,
    format: (v) => (v === 0 ? 'Off' : v.toFixed(1)),
  },
  {
    key: 'clahe_tile_grid_size',
    label: 'Grilla CLAHE',
    description: 'Tamaño de las regiones ecualizadas.',
    min: 2,
    max: 16,
    step: 1,
    format: (v) => `${v}×${v}`,
  },
  {
    key: 'brightness',
    label: 'Brillo',
    description: 'Aclara u oscurece la imagen.',
    min: -100,
    max: 100,
    step: 1,
    format: (v) => (v > 0 ? `+${v}` : `${v}`),
  },
  {
    key: 'contrast',
    label: 'Contraste',
    description: 'Diferencia entre zonas claras y oscuras.',
    min: 0.5,
    max: 2,
    step: 0.05,
    format: (v) => `${v.toFixed(2)}×`,
  },
  {
    key: 'saturation',
    label: 'Saturación',
    description: 'Intensidad de los colores de la tinción.',
    min: 0,
    max: 2,
    step: 0.05,
    format: (v) => `${v.toFixed(2)}×`,
  },
];
