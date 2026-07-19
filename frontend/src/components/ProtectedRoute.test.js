import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';

import { AuthContext } from '../context/AuthContext';
import ProtectedRoute from './ProtectedRoute';


function renderRoute(isLoggedIn) {
  return render(
    <AuthContext.Provider value={{ isLoggedIn }}>
      <MemoryRouter initialEntries={['/private']}>
        <Routes>
          <Route path="/login" element={<div>Login page</div>} />
          <Route path="/private" element={<ProtectedRoute><div>Private page</div></ProtectedRoute>} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

test('redirects anonymous users to login', () => {
  renderRoute(false);
  expect(screen.getByText('Login page')).toBeInTheDocument();
});

test('renders protected content for authenticated users', () => {
  renderRoute(true);
  expect(screen.getByText('Private page')).toBeInTheDocument();
});
