import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';

import { AuthContext } from '../context/AuthContext';
import api from '../services/api';
import Login from './Login';


jest.mock('../services/api', () => ({
  __esModule: true,
  default: { post: jest.fn() },
}));


function renderLogin(login = jest.fn()) {
  render(
    <AuthContext.Provider value={{ isLoggedIn: false, login }}>
      <MemoryRouter><Login /></MemoryRouter>
    </AuthContext.Provider>,
  );
  return login;
}

test('sign in calls the login endpoint', async () => {
  const user = userEvent.setup();
  const login = renderLogin();
  api.post.mockResolvedValueOnce({ data: { token: 'valid-token' } });
  await user.type(screen.getByLabelText('Adresse email'), 'user@example.com');
  await user.type(screen.getByLabelText('Mot de passe'), 'StrongPassword1');
  await user.click(screen.getByRole('button', { name: 'Se connecter' }));
  await waitFor(() => expect(api.post).toHaveBeenCalledWith('auth/login', {
    email: 'user@example.com', password: 'StrongPassword1',
  }));
  expect(login).toHaveBeenCalledWith('valid-token');
});

test('sign up verifies the code before setting the password', async () => {
  const user = userEvent.setup();
  const login = renderLogin();
  api.post
    .mockResolvedValueOnce({ data: {} })
    .mockResolvedValueOnce({ data: { verificationToken: 'verification-token' } })
    .mockResolvedValueOnce({ data: { token: 'access-token' } });

  await user.click(screen.getByRole('tab', { name: "S'inscrire" }));
  await user.type(screen.getByLabelText('Adresse email'), 'new@example.com');
  await user.type(screen.getByLabelText('Choisir un mot de passe'), 'StrongPassword1');
  await user.click(screen.getByRole('button', { name: "Valider l'inscription" }));
  await user.type(await screen.findByLabelText('Code de vérification'), '123456');
  await user.click(screen.getByRole('button', { name: 'Vérifier le code' }));

  await waitFor(() => expect(api.post).toHaveBeenNthCalledWith(2, 'auth/verify-code', {
    email: 'new@example.com', code: '123456',
  }));
  expect(api.post).toHaveBeenNthCalledWith(3, 'auth/set-password', {
    email: 'new@example.com',
    password: 'StrongPassword1',
    verificationToken: 'verification-token',
  });
  expect(login).toHaveBeenCalledWith('access-token');
});
