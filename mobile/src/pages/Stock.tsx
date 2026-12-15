import {
  IonContent, IonHeader, IonItem, IonLabel, IonList, IonNote, IonPage, IonProgressBar, IonRefresher,
  IonRefresherContent, IonSkeletonText, IonText, IonTitle, IonToolbar, useIonViewWillEnter,
} from '@ionic/react';
import { useState } from 'react';
import { Producto, productos as getProductos } from '../services/api';
import { cantidad, pesos } from '../services/formato';

export default function Stock() {
  const [lista, setLista] = useState<Producto[] | null>(null);
  const [error, setError] = useState('');

  const cargar = () =>
    getProductos()
      .then((p) => { setLista([...p].sort((a, b) => b.stock - a.stock)); setError(''); })
      .catch((e) => setError((e as Error).message));

  useIonViewWillEnter(() => { cargar(); });
  const max = Math.max(1, ...(lista || []).map((p) => p.stock));

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar color="primary">
          <IonTitle><div className="saludo">Solo lotes validados</div>Stock de la cooperativa</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="fondo">
        <IonRefresher slot="fixed" onIonRefresh={async (e) => { await cargar(); e.detail.complete(); }}>
          <IonRefresherContent />
        </IonRefresher>
        {error && <IonText color="danger"><p className="ion-padding">{error}</p></IonText>}
        <IonList inset>
          {lista === null && !error && [1, 2, 3].map((i) => <IonItem key={i}><IonLabel><IonSkeletonText animated /></IonLabel></IonItem>)}
          {lista?.map((p) => (
            <IonItem key={p.id}>
              <IonLabel>
                <div className="fila-stock"><b>{p.name}</b><span>{cantidad(p.stock, p.unidad)}</span></div>
                <IonProgressBar value={p.stock / max} className="barra" />
                <IonNote>{pesos(p.precio_referencia)} por {p.unidad}</IonNote>
              </IonLabel>
            </IonItem>
          ))}
        </IonList>
      </IonContent>
    </IonPage>
  );
}
