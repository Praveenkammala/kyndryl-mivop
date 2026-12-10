import { render, screen } from '@testing-library/react';
import { describe, it, expect, beforeEach } from 'vitest';
import App from './App';

describe('Kyndryl MIVOP Frontend', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('renders enterprise login screen with simulated telemetry notice', () => {
    render(<App />);
    expect(screen.getByText(/Kyndryl MIVOP/i)).toBeInTheDocument();
    expect(screen.getByText(/Sign In to MIVOP/i)).toBeInTheDocument();
    expect(screen.getByText(/simulated/i)).toBeInTheDocument();
  });
});
