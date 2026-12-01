import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import AnalysisDetailPage from './AnalysisDetailPage';
import { ToastProvider } from '../../contexts/ToastContext';
import { analysisAPI, cellClassesAPI } from '../../services/api';
import type { AnalysisListItem, CellClass } from '../../types/api';

vi.mock('../../services/api', () => ({
  analysisAPI: { getById: vi.fn(), submitFeedback: vi.fn(), delete: vi.fn() },
  cellClassesAPI: { getAll: vi.fn() },
}));

const MODEL_CLASSES = [
  'Basófilo', 'Blasto', 'Eosinófilo', 'Linfocito', 'Metamielocito',
  'Mielocito', 'Monocito', 'Neutrófilo', 'Neutrófilo inmaduro', 'Promielocito',
];

const CATALOG: CellClass[] = MODEL_CLASSES.map((nombre, index) => ({ id: index + 1, nombre }));

const ANALYSIS: AnalysisListItem = {
  id: '5eb75a05-76ec-4856-87c4-dfddfba8fc64',
  imagen_url: 'https://res.cloudinary.com/frotis/processed.jpg',
  estado: 'COMPLETED',
  fecha: '2026-11-30T21:00:00Z',
  total_detecciones: 1,
  distribucion: { Neutrófilo: { cantidad: 1, porcentaje: 100 } },
  detecciones: [{ id: 'det-1', clase: 'Neutrófilo', confianza: 0.9, bbox: [10, 10, 60, 60] }],
};

function renderDetail() {
  return render(
    <MemoryRouter initialEntries={[`/analysis/${ANALYSIS.id}`]}>
      <ToastProvider>
        <Routes>
          <Route path="/analysis/:id" element={<AnalysisDetailPage />} />
        </Routes>
      </ToastProvider>
    </MemoryRouter>
  );
}

/** Simula que la imagen cargó con un tamaño real y ocupa 400×300 px en pantalla. */
function loadViewerImage(): void {
  const img = screen.getByAltText('Frotis sanguíneo para análisis');
  Object.defineProperty(img, 'naturalWidth', { value: 800 });
  Object.defineProperty(img, 'naturalHeight', { value: 600 });
  img.getBoundingClientRect = () => ({ left: 0, top: 0, width: 400, height: 300 }) as DOMRect;
  fireEvent.load(img);
}

function drawBox(): void {
  const canvas = screen.getByLabelText('Imagen de frotis sanguíneo');
  fireEvent.mouseDown(canvas, { button: 0, clientX: 100, clientY: 100 });
  fireEvent.mouseMove(canvas, { clientX: 200, clientY: 180 });
  fireEvent.mouseUp(canvas);
}

describe('AnalysisDetailPage — tipos celulares en las correcciones', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(analysisAPI.getById).mockResolvedValue(ANALYSIS);
    vi.mocked(cellClassesAPI.getAll).mockResolvedValue(CATALOG);
  });

  it('ofrece los 10 tipos celulares al agregar una detección dibujando', async () => {
    const user = userEvent.setup();
    renderDetail();

    await user.click(await screen.findByRole('button', { name: /corregir predicciones/i }));
    await user.click(screen.getByRole('button', { name: /dibujar/i }));
    loadViewerImage();
    drawBox();

    const select = await screen.findByLabelText('Tipo celular:');
    const options = within(select).getAllByRole('option').map((o) => o.textContent);
    expect(options).toEqual(MODEL_CLASSES);
    expect(select).toHaveValue('Neutrófilo');
  });

  it('permite agregar una detección con un tipo que no estaba entre los 5 originales', async () => {
    const user = userEvent.setup();
    renderDetail();

    await user.click(await screen.findByRole('button', { name: /corregir predicciones/i }));
    await user.click(screen.getByRole('button', { name: /dibujar/i }));
    loadViewerImage();
    drawBox();
    await user.selectOptions(await screen.findByLabelText('Tipo celular:'), 'Promielocito');
    await user.click(screen.getByRole('button', { name: 'Agregar célula' }));

    expect(screen.getByText('Agregar célula: Promielocito')).toBeInTheDocument();
  });

  it('ofrece los 10 tipos celulares al corregir una detección existente', async () => {
    const user = userEvent.setup();
    const { container } = renderDetail();

    await user.click(await screen.findByRole('button', { name: /corregir predicciones/i }));
    loadViewerImage();
    await user.click(container.querySelector('.bbox') as HTMLElement);

    const select = await screen.findByLabelText('Cambiar clase celular:');
    expect(within(select).getAllByRole('option')).toHaveLength(10);
    expect(select).toHaveValue('Neutrófilo');
  });
});
