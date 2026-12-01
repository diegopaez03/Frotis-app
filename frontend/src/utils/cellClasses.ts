/**
 * utils/cellClasses.ts
 * ---------------------
 * Helpers para elegir una clase celular válida del catálogo.
 */

export const DEFAULT_CELL_CLASS = 'Neutrófilo';

/**
 * Retorna `selected` si existe en el catálogo; si no, la clase por defecto
 * (o la primera disponible). Retorna '' mientras el catálogo está vacío.
 */
export function resolveCellClass(selected: string, classNames: string[]): string {
  if (classNames.includes(selected)) return selected;
  if (classNames.includes(DEFAULT_CELL_CLASS)) return DEFAULT_CELL_CLASS;
  return classNames[0] ?? '';
}
