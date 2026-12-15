// Utilidades de formato compartidas por las paginas.
export const ESTADOS: Record<string, { texto: string; color: string }> = {
  pendiente: { texto: 'Pendiente', color: 'warning' },
  validado: { texto: 'Validado', color: 'success' },
  rechazado: { texto: 'Rechazado', color: 'danger' },
};

const UNIDADES: Record<string, [string, string]> = {
  kg: ['kg', 'kg'],
  caja: ['caja', 'cajas'],
  unidad: ['unidad', 'unidades'],
  saco: ['saco', 'sacos'],
};

export function cantidad(valor: string | number, unidad: string) {
  const n = Number(valor);
  const [uno, varios] = UNIDADES[unidad] || [unidad, unidad];
  return n.toLocaleString('es-CL') + ' ' + (n === 1 ? uno : varios);
}

export function fecha(iso: string) {
  const [a, m, d] = iso.slice(0, 10).split('-');
  return d + '/' + m + '/' + a;
}

export const pesos = (n: number) => '$' + n.toLocaleString('es-CL');

export const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
