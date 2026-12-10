import { render, screen } from '@testing-library/react';
import App from './App';

test('renders the three Ghost Machine tabs', () => {
  render(<App />);
  expect(screen.getByText(/Scene Generator/i)).toBeInTheDocument();
  expect(screen.getByText(/Offline Chat/i)).toBeInTheDocument();
  expect(screen.getByText(/Audit Log/i)).toBeInTheDocument();
});
