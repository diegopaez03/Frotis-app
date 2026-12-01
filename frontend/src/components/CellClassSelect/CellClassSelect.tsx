/**
 * components/CellClassSelect/CellClassSelect.tsx
 * -----------------------------------------------
 * Selector de clase celular usado en las correcciones del análisis.
 */

interface CellClassSelectProps {
  id: string;
  label: string;
  value: string;
  classNames: string[];
  onChange: (className: string) => void;
  error?: string | null;
}

export default function CellClassSelect({
  id,
  label,
  value,
  classNames,
  onChange,
  error = null,
}: CellClassSelectProps) {
  const isLoading = classNames.length === 0 && !error;
  const isUnavailable = classNames.length === 0;

  return (
    <div className="detail-modal-field">
      <label htmlFor={id}>{label}</label>
      <select
        id={id}
        value={isUnavailable ? '' : value}
        onChange={(e) => onChange(e.target.value)}
        className="select-input"
        disabled={isUnavailable}
        aria-invalid={!!error}
      >
        {isUnavailable ? (
          <option value="">{isLoading ? 'Cargando clases…' : 'No disponible'}</option>
        ) : (
          classNames.map((cls) => (
            <option key={cls} value={cls}>
              {cls}
            </option>
          ))
        )}
      </select>
      {error && <span className="form-error" role="alert">{error}</span>}
    </div>
  );
}
