// Estado de la sesion compartido por toda la app (patron Provider de React).
import { createContext, ReactNode, useContext, useEffect, useState } from 'react';
import * as api from '../services/api';

interface Auth {
  usuario: api.Usuario | null;
  cargando: boolean;
  entrar: (u: string, p: string) => Promise<void>;
  salir: () => Promise<void>;
}

const AuthContext = createContext<Auth>(null as unknown as Auth);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<api.Usuario | null>(null);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    // si ya habia un token guardado se recupera la sesion sin pedir la clave
    (async () => {
      if (await api.getToken()) {
        try {
          setUsuario(await api.yo());
        } catch (e) {
          if (e instanceof api.SinConexion) {
            // sin señal se deja entrar igual para registrar lotes en la cola
            setUsuario({ username: '', es_admin: false, productor: null });
          } else {
            await api.logout();
          }
        }
      }
      setCargando(false);
    })();
  }, []);

  const entrar = async (u: string, p: string) => setUsuario(await api.login(u, p));
  const salir = async () => {
    await api.logout();
    setUsuario(null);
  };

  return <AuthContext.Provider value={{ usuario, cargando, entrar, salir }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
