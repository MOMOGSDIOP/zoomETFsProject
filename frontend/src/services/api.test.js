import { normalizeApiBaseUrl } from './api';

jest.mock('axios', () => ({
  __esModule: true,
  default: {
    create: () => ({ interceptors: { request: { use: jest.fn() } } }),
  },
}));


test('uses a same-origin API default and normalizes trailing slashes', () => {
  expect(normalizeApiBaseUrl(undefined)).toBe('/api/');
  expect(normalizeApiBaseUrl('https://api.example.com')).toBe('https://api.example.com/');
  expect(normalizeApiBaseUrl('/custom/')).toBe('/custom/');
});
