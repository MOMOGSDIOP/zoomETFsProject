import { isTokenValid } from './AuthContext';


function tokenWithExpiry(exp) {
  const payload = btoa(JSON.stringify({ exp })).replace(/=/g, '').replace(/\+/g, '-').replace(/\//g, '_');
  return `header.${payload}.signature`;
}

test('accepts only unexpired JWT-shaped tokens', () => {
  expect(isTokenValid(tokenWithExpiry(Math.floor(Date.now() / 1000) + 60))).toBe(true);
  expect(isTokenValid(tokenWithExpiry(Math.floor(Date.now() / 1000) - 60))).toBe(false);
  expect(isTokenValid('not-a-token')).toBe(false);
});
