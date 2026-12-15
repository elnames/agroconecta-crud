// Servicio que habla con la API de Django. Las paginas no usan fetch directo,
// asi la URL del servidor y el token se manejan en un solo lugar.
import { Preferences } from '@capacitor/preferences';

export const API_URL = (import.meta.env.VITE_API_URL as string) || 'https://agroconecta-crud.onrender.com';

export interface Usuario {
  username: string;
  es_admin: boolean;
  productor: string | null;
}

export interface Producto {
  id: number;
  name: string;
  unidad: string;
  precio_referencia: number;
  stock: number;
}

export interface Lote {
  id: number;
  codigo: string;
  producto: number;
  producto_nombre: string;
  unidad: string;
  productor_nombre: string;
  cantidad: string;
  calidad: 'primera' | 'segunda' | 'descarte';
  fecha_cosecha: string;
  foto: string | null;
  latitud: string | null;
  longitud: string | null;
  observaciones: string;
  estado: 'pendiente' | 'validado' | 'rechazado';
}

export interface NuevoLote {
  producto: number;
  cantidad: string;
  calidad: string;
  fecha_cosecha: string;
  observaciones: string;
  latitud: number | null;
  longitud: number | null;
  foto: string; // dataURL de la foto tomada con la camara
}

// error que significa "no hay conexion", para guardar el lote en la cola
export class SinConexion extends Error {}

const TOKEN_KEY = 'token';

export async function getToken(): Promise<string | null> {
  return (await Preferences.get({ key: TOKEN_KEY })).value;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = await getToken();
  const headers = new Headers(options.headers);
  if (token) headers.set('Authorization', 'Token ' + token);
  let res: Response;
  try {
    res = await fetch(API_URL + path, { ...options, headers });
  } catch {
    throw new SinConexion('No hay conexión con el servidor');
  }
  if (!res.ok) {
    let detalle = 'Error ' + res.status;
    try {
      const body = await res.json();
      detalle = body.detail || body.non_field_errors?.[0] || JSON.stringify(body);
    } catch {
      /* respuesta sin JSON */
    }
    throw new Error(detalle);
  }
  return res.json() as Promise<T>;
}

export async function login(username: string, password: string): Promise<Usuario> {
  const body = new FormData();
  body.append('username', username);
  body.append('password', password);
  const data = await request<Usuario & { token: string }>('/api/token/', { method: 'POST', body });
  await Preferences.set({ key: TOKEN_KEY, value: data.token });
  return { username: data.username, es_admin: data.es_admin, productor: data.productor };
}

export async function logout() {
  await Preferences.remove({ key: TOKEN_KEY });
}

export const yo = () => request<Usuario>('/api/yo/');
export const misLotes = () => request<Lote[]>('/api/mis-lotes/');
export const lote = (id: number) => request<Lote>('/api/lotes/' + id + '/');
export const productos = () =>
  request<{ productos: Producto[] }>('/api/productos/').then((r) => r.productos);

function dataUrlABlob(dataUrl: string): Blob {
  const [meta, b64] = dataUrl.split(',');
  const tipo = meta.match(/:(.*?);/)?.[1] || 'image/jpeg';
  const bytes = atob(b64);
  const arr = new Uint8Array(bytes.length);
  for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
  return new Blob([arr], { type: tipo });
}

export async function crearLote(l: NuevoLote): Promise<Lote> {
  const body = new FormData();
  body.append('producto', String(l.producto));
  body.append('cantidad', l.cantidad);
  body.append('calidad', l.calidad);
  body.append('fecha_cosecha', l.fecha_cosecha);
  body.append('observaciones', l.observaciones);
  if (l.latitud !== null && l.longitud !== null) {
    body.append('latitud', l.latitud.toFixed(6));
    body.append('longitud', l.longitud.toFixed(6));
  }
  body.append('foto', dataUrlABlob(l.foto), 'lote.jpg');
  return request<Lote>('/api/lotes/', { method: 'POST', body });
}
