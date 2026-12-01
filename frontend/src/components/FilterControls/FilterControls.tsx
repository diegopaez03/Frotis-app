/**
 * components/FilterControls/FilterControls.tsx
 * ----------------------------------------------
 * Panel de sliders para ajustar los filtros de la imagen antes del análisis.
 */

import { DEFAULT_IMAGE_FILTERS, FILTER_DEFINITIONS } from '../../constants/imageFilters';
import type { ImageFilters } from '../../types/api';
import './FilterControls.css';

interface FilterControlsProps {
  filters: ImageFilters;
  onChange: (filters: ImageFilters) => void;
  isDisabled?: boolean;
  isPreviewLoading?: boolean;
}

function areDefaultFilters(filters: ImageFilters): boolean {
  return FILTER_DEFINITIONS.every(({ key }) => filters[key] === DEFAULT_IMAGE_FILTERS[key]);
}

export default function FilterControls({
  filters,
  onChange,
  isDisabled = false,
  isPreviewLoading = false,
}: FilterControlsProps) {
  const handleSliderChange = (key: keyof ImageFilters, value: number): void => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <section className="filter-controls" aria-labelledby="filter-controls-title">
      <header className="filter-controls-header">
        <h3 id="filter-controls-title" className="filter-controls-title">
          Filtros de imagen
          {isPreviewLoading && (
            <span className="filter-controls-status" role="status">
              Actualizando vista previa…
            </span>
          )}
        </h3>
        <button
          type="button"
          className="btn btn-ghost btn-sm"
          onClick={() => onChange({ ...DEFAULT_IMAGE_FILTERS })}
          disabled={isDisabled || areDefaultFilters(filters)}
        >
          Restablecer
        </button>
      </header>

      {FILTER_DEFINITIONS.map(({ key, label, description, min, max, step, format }) => {
        const inputId = `filter-${key}`;
        return (
          <div key={key} className="filter-control">
            <div className="filter-control-header">
              <label htmlFor={inputId} className="filter-control-label">
                {label}
              </label>
              <output htmlFor={inputId} className="filter-control-value">
                {format(filters[key])}
              </output>
            </div>
            <input
              id={inputId}
              type="range"
              className="filter-control-slider"
              min={min}
              max={max}
              step={step}
              value={filters[key]}
              onChange={(e) => handleSliderChange(key, Number(e.target.value))}
              disabled={isDisabled}
              aria-describedby={`${inputId}-description`}
            />
            <p id={`${inputId}-description`} className="filter-control-description">
              {description}
            </p>
          </div>
        );
      })}
    </section>
  );
}
