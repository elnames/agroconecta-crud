// Lee la posicion del GPS con el plugin de Capacitor.
// En Android usa el GPS nativo y en el navegador la API de geolocalizacion.
import { Geolocation } from '@capacitor/geolocation';

export interface Ubicacion {
  lat: number;
  lng: number;
  precision: number;
}

export async function obtenerUbicacion(): Promise<Ubicacion> {
  const pos = await Geolocation.getCurrentPosition({ enableHighAccuracy: true, timeout: 10000 });
  return { lat: pos.coords.latitude, lng: pos.coords.longitude, precision: pos.coords.accuracy };
}
