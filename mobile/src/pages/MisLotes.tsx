import {
  IonBadge, IonContent, IonFab, IonFabButton, IonHeader, IonIcon, IonItem, IonLabel, IonList, IonPage,
  IonRefresher, IonRefresherContent, IonSkeletonText, IonText, IonTitle, IonToolbar, useIonViewWillEnter,
} from '@ionic/react';
import { add, cloudOfflineOutline } from 'ionicons/icons';
import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Lote, misLotes, SinConexion } from '../services/api';
import { cantidad, capital, ESTADOS, fecha } from '../services/formato';

export default function MisLotes() {
  const { usuario } = useAuth();
  const [lotes, setLotes] = useState<Lote[] | null>(null);
  const [error, setError] = useState('');

  const cargar = async () => {
    try {
      setLotes(await misLotes());
      setError('');
    } catch (e) {
      setError(e instanceof SinConexion ? 'Sin conexión. Puedes registrar lotes y se enviarán después.' : (e as Error).message);
      setLotes((l) => l || []);
    }
  };

  // se recarga cada vez que se vuelve a la pantalla (por ejemplo, despues de registrar)
  useIonViewWillEnter(() => { cargar(); });

  const contar = (estado: string) => (lotes || []).filter((l) => l.estado === estado).length;

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar color="primary">
          <IonTitle>
            <div className="saludo">Hola, {usuario?.productor || usuario?.username}</div>
            Mis lotes
          </IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="fondo">
        <IonRefresher slot="fixed" onIonRefresh={async (e) => { await cargar(); e.detail.complete(); }}>
          <IonRefresherContent />
        </IonRefresher>
        <div className="stats">
          {(['pendiente', 'validado', 'rechazado'] as const).map((e) => (
            <div className="stat" key={e}>
              <b>{lotes ? contar(e) : '-'}</b>
              <span>{ESTADOS[e].texto}s</span>
            </div>
          ))}
        </div>
        {error && (
          <div className="aviso"><IonIcon icon={cloudOfflineOutline} /> {error}</div>
        )}
        <IonList inset>
          {lotes === null && [1, 2, 3].map((i) => (
            <IonItem key={i}><IonLabel><IonSkeletonText animated style={{ width: '60%' }} /><IonSkeletonText animated style={{ width: '80%' }} /></IonLabel></IonItem>
          ))}
          {lotes?.length === 0 && !error && (
            <IonItem><IonLabel><IonText color="medium">Todavía no registras lotes. Toca + para empezar.</IonText></IonLabel></IonItem>
          )}
          {lotes?.map((l) => (
            <IonItem key={l.id} routerLink={'/lotes/' + l.id} detail>
              <IonLabel>
                <h2><b>{l.codigo}</b> {l.producto_nombre}</h2>
                <p>{cantidad(l.cantidad, l.unidad)} · {capital(l.calidad)} · {fecha(l.fecha_cosecha)}</p>
              </IonLabel>
              <IonBadge slot="end" color={ESTADOS[l.estado].color}>{ESTADOS[l.estado].texto}</IonBadge>
            </IonItem>
          ))}
        </IonList>
        <IonFab slot="fixed" vertical="bottom" horizontal="end">
          <IonFabButton color="secondary" routerLink="/registrar" aria-label="Registrar lote">
            <IonIcon icon={add} />
          </IonFabButton>
        </IonFab>
      </IonContent>
    </IonPage>
  );
}
