import {
  IonBadge, IonButton, IonContent, IonHeader, IonIcon, IonItem, IonLabel, IonList, IonPage, IonSpinner,
  IonTitle, IonToolbar, useIonToast, useIonViewWillEnter,
} from '@ionic/react';
import { cloudDoneOutline, cloudOfflineOutline } from 'ionicons/icons';
import { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { API_URL } from '../services/api';
import { LoteEnCola, leerCola, sincronizar, ultimaSync } from '../services/cola';
import { capital, fecha } from '../services/formato';

export default function Sincronizar() {
  const { salir } = useAuth();
  const [toast] = useIonToast();
  const [cola, setCola] = useState<LoteEnCola[]>([]);
  const [ultima, setUltima] = useState<string | null>(null);
  const [enLinea, setEnLinea] = useState(navigator.onLine);
  const [enviando, setEnviando] = useState(false);

  const refrescar = async () => { setCola(await leerCola()); setUltima(await ultimaSync()); };
  useIonViewWillEnter(() => { refrescar(); });

  useEffect(() => {
    const on = () => setEnLinea(true);
    const off = () => setEnLinea(false);
    window.addEventListener('online', on);
    window.addEventListener('offline', off);
    return () => { window.removeEventListener('online', on); window.removeEventListener('offline', off); };
  }, []);

  const enviar = async () => {
    setEnviando(true);
    const r = await sincronizar();
    await refrescar();
    setEnviando(false);
    if (r.enviados) toast({ message: r.enviados + ' lote(s) enviados.', duration: 2000, color: 'success' });
    else if (r.pendientes) toast({ message: r.errores[0] || 'Sigue sin conexión. Intenta más tarde.', duration: 2500, color: 'medium' });
    else toast({ message: 'No hay lotes pendientes de envío.', duration: 2000 });
  };

  const cerrar = async () => { await salir(); };

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar color="primary">
          <IonTitle><div className="saludo">Trabajo sin conexión</div>Sincronización</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding fondo">
        <div className={enLinea ? 'ok' : 'aviso'}>
          <IonIcon icon={enLinea ? cloudDoneOutline : cloudOfflineOutline} />{' '}
          {enLinea ? 'Con conexión al servidor.' : 'Estás sin conexión. Los lotes que registres quedan guardados en el teléfono.'}
        </div>
        <IonList inset className="sin-margen">
          {cola.length === 0 && <IonItem><IonLabel color="medium">No hay lotes esperando envío.</IonLabel></IonItem>}
          {cola.map((l) => (
            <IonItem key={l.uid}>
              <IonLabel>
                <h2><b>{l.producto_nombre}</b></h2>
                <p>{l.cantidad} · {capital(l.calidad)} · {fecha(l.fecha_cosecha)} · foto{l.latitud !== null ? ' y GPS' : ''} guardados</p>
              </IonLabel>
              <IonBadge slot="end" color="warning">En cola</IonBadge>
            </IonItem>
          ))}
        </IonList>
        <p className="nota">
          {ultima ? 'Última sincronización: ' + new Date(ultima).toLocaleString('es-CL') : 'Aún no se ha sincronizado desde este teléfono.'}
        </p>
        <IonButton expand="block" className="grande" onClick={enviar} disabled={enviando}>
          {enviando ? <IonSpinner name="dots" /> : 'Sincronizar ahora'}
        </IonButton>
        <IonButton expand="block" fill="outline" color="danger" className="mt" onClick={cerrar}>Cerrar sesión</IonButton>
        <p className="nota pie">Servidor: {API_URL.replace('https://', '')}</p>
      </IonContent>
    </IonPage>
  );
}
