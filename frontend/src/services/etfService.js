import api from './api';


export async function fetchETF() {
  const response = await api.get('etfs/full');
  return response.data;
}
