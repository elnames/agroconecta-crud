// Cola de lotes guardados sin conexion. Se guardan en el telefono
// y se envian a la API cuando vuelve la señal (mejora M4).
import { Preferences } from '@capacitor/preferences';
import { crearLote, NuevoLote, SinConexion } from './api';

const KEY = 'cola_lotes';

export interface LoteEnCola extends NuevoLote {
  uid: string;
  producto_nombre: string;
  guardado: string;
}

export async function leerCola(): Promise<LoteEnCola[]> {
  const { value } = await Preferences.get({ key: KEY });
  return value ? JSON.parse(value) : [];
}

async function guardarCola(cola: LoteEnCola[]) {
  await Preferences.set({ key: KEY, value: JSON.stringify(cola) });
}

export async function encolar(l: NuevoLote, producto_nombre: string) {
  const cola = await leerCola();
  cola.push({ ...l, producto_nombre, uid: Date.now().toString(36), guardado: new Date().toISOString() });
  await guardarCola(cola);
}

export interface ResultadoSync {
  enviados: number;
  pendientes: number;
  errores: string[];
}

export async function sincronizar(): Promise<ResultadoSync> {
  const cola = await leerCola();
  const quedan: LoteEnCola[] = [];
  const errores: string[] = [];
  let enviados = 0;
  for (const item of cola) {
    try {
      await crearLote(item);
      enviados++;
    } catch (e) {
      // si sigue sin señal o el servidor lo rechaza, se queda en la cola
      quedan.push(item);
      if (!(e instanceof SinConexion)) errores.push((e as Error).message);
    }
  }
  await guardarCola(quedan);
  if (enviados > 0) {
    await Preferences.set({ key: 'ultima_sync', value: new Date().toISOString() });
  }
  return { enviados, pendientes: quedan.length, errores };
}

export async function ultimaSync(): Promise<string | null> {
  return (await Preferences.get({ key: 'ultima_sync' })).value;
}
