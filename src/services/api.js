import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import { BASE_URL as DEV_BASE_URL } from '../config/backend';

// Determine a sensible baseURL at runtime.
// - If running in Expo on a physical device, use the developer machine IP found in
//   Constants.manifest?.debuggerHost (format: '192.168.x.x:19000')
// - If on Android emulator, try 10.0.2.2 which maps to host machine's localhost.
// - Fallback to localhost for web testing.
function pickBaseURL() {
  // If developer explicitly set a backend URL in `src/config/backend.js`, use it.
  if (DEV_BASE_URL && DEV_BASE_URL.trim().length > 0) {
    return DEV_BASE_URL.trim();
  }
  // Default development port for Django
  const DJANGO_PORT = '8000';

  try {
    const manifest = Constants.manifest || Constants.expoConfig || {};
    const debuggerHost = manifest.debuggerHost || (manifest.bundleUrl && manifest.bundleUrl.split(':')[1]);
    if (manifest.debuggerHost) {
      // debuggerHost is like '192.168.1.42:19000'
      const host = manifest.debuggerHost.split(':')[0];
      return `http://${host}:${DJANGO_PORT}`;
    }
  } catch (e) {
    // ignore
  }

  // If Android emulator, prefer this special alias
  if (Constants.platform?.android) {
    return `http://10.0.2.2:${DJANGO_PORT}`;
  }

  // Last resort localhost (useful for web or if you tunnel)
  return `http://localhost:${DJANGO_PORT}`;
}

const api = axios.create({ baseURL: pickBaseURL() });

api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('jwt_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default api;