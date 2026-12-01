import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import WorkspacePage from './WorkspacePage';
import { ToastProvider } from '../../contexts/ToastContext';
import { analysisAPI } from '../../services/api';
import type { ImageFilters, UploadAndPredictResult } from '../../types/api';

vi.mock('../../services/api', () => ({
  analysisAPI: {
    previewFilters: vi.fn(),
    uploadAndPredict: vi.fn(),
    predict: vi.fn(),
  },
}));

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: () => ({ isAuthenticated: false }),
}));

const previewFilters = vi.mocked(analysisAPI.previewFilters);
const uploadAndPredict = vi.mocked(analysisAPI.uploadAndPredict);

const DEFAULT_FILTERS: ImageFilters = {
  clahe_clip_limit: 2,
  clahe_tile_grid_size: 8,
  brightness: 0,
  contrast: 1,
  saturation: 1,
};

const ANALYSIS_RESULT: UploadAndPredictResult = {
  cloudinary_url: 'https://res.cloudinary.com/frotis/processed.jpg',
  prediction: { analisis_id: null, total_detecciones: 0, distribucion: {}, detecciones: [] },
};

function renderWorkspace() {
  return render(
    <MemoryRouter>
      <ToastProvider>
        <WorkspacePage />
      </ToastProvider>
    </MemoryRouter>
  );
}

async function uploadSmear(file = new File(['frotis'], 'frotis.png', { type: 'image/png' })) {
  const user = userEvent.setup();
  await user.upload(document.getElementById('workspace-file-input') as HTMLInputElement, file);
  return file;
}

describe('WorkspacePage — configuración de filtros', () => {
  let objectUrlCounter = 0;

  beforeEach(() => {
    vi.clearAllMocks();
    objectUrlCounter = 0;
    URL.createObjectURL = vi.fn(() => `blob:frotis/${++objectUrlCounter}`);
    URL.revokeObjectURL = vi.fn();
    previewFilters.mockResolvedValue(new Blob(['filtrada'], { type: 'image/jpeg' }));
    uploadAndPredict.mockResolvedValue(ANALYSIS_RESULT);
  });

  it('muestra la imagen con los filtros por defecto al subirla', async () => {
    renderWorkspace();

    const file = await uploadSmear();

    await waitFor(() => expect(previewFilters).toHaveBeenCalledWith(file, DEFAULT_FILTERS, expect.any(AbortSignal)));
    await waitFor(() =>
      expect(screen.getByAltText('Frotis sanguíneo para análisis')).toHaveAttribute('src', 'blob:frotis/2')
    );
  });

  it('actualiza la vista previa al mover un slider', async () => {
    renderWorkspace();
    const file = await uploadSmear();
    await waitFor(() => expect(previewFilters).toHaveBeenCalledTimes(1));

    fireEvent.change(screen.getByLabelText('Brillo'), { target: { value: '25' } });

    expect(screen.getByText('+25')).toBeInTheDocument();
    await waitFor(() =>
      expect(previewFilters).toHaveBeenLastCalledWith(
        file,
        { ...DEFAULT_FILTERS, brightness: 25 },
        expect.any(AbortSignal)
      )
    );
  });

  it('analiza la imagen con los filtros configurados al presionar aplicar', async () => {
    const user = userEvent.setup();
    renderWorkspace();
    const file = await uploadSmear();

    fireEvent.change(screen.getByLabelText('Contraste'), { target: { value: '1.5' } });
    fireEvent.change(screen.getByLabelText('Saturación'), { target: { value: '0.5' } });
    await user.click(screen.getByRole('button', { name: /aplicar filtros y analizar/i }));

    await waitFor(() =>
      expect(uploadAndPredict).toHaveBeenCalledWith(file, {
        ...DEFAULT_FILTERS,
        contrast: 1.5,
        saturation: 0.5,
      })
    );
  });

  it('restablece los filtros por defecto', async () => {
    const user = userEvent.setup();
    renderWorkspace();
    await uploadSmear();
    const brightness = screen.getByLabelText('Brillo');

    fireEvent.change(brightness, { target: { value: '-40' } });
    await user.click(screen.getByRole('button', { name: 'Restablecer' }));

    expect(brightness).toHaveValue('0');
    expect(screen.getByRole('button', { name: 'Restablecer' })).toBeDisabled();
  });

  it('compacta la zona de carga una vez elegida la imagen', async () => {
    renderWorkspace();
    expect(screen.getByText('Arrastra tu imagen aquí')).toBeInTheDocument();

    await uploadSmear();

    expect(screen.queryByText('Arrastra tu imagen aquí')).not.toBeInTheDocument();
    expect(screen.getByText('frotis.png')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /cambiar imagen/i })).toBeInTheDocument();
  });

  it('permite reemplazar la imagen desde la zona compacta', async () => {
    renderWorkspace();
    await uploadSmear();

    const replacement = await uploadSmear(new File(['otro'], 'otro_frotis.jpg', { type: 'image/jpeg' }));

    expect(screen.getByText('otro_frotis.jpg')).toBeInTheDocument();
    await waitFor(() =>
      expect(previewFilters).toHaveBeenLastCalledWith(replacement, DEFAULT_FILTERS, expect.any(AbortSignal))
    );
  });

  it('informa cuando no se puede generar la vista previa', async () => {
    previewFilters.mockRejectedValue({ type: 'VALIDATION_ERROR', message: 'La imagen enviada no es válida.' });
    renderWorkspace();

    await uploadSmear();

    expect(await screen.findByRole('alert')).toHaveTextContent('La imagen enviada no es válida.');
  });
});
