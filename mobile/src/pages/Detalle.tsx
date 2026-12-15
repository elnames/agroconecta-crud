import {
  IonBackButton, IonBadge, IonButtons, IonContent, IonHeader, IonItem, IonLabel, IonList, IonPage,
  IonSpinner, IonText, IonTitle, IonToolbar, useIonViewWillEnter,
} from '@ionic/react';
import { useState } from 'react';
import { useParams } from 'react-router';
import { Lote, lote as getLote } from '../services/api';
import { cantidad, capital, ESTADOS, fecha } from '../services/formato';

export default function Detalle() {
  const { id } = useParams<{ id: string }>();
  const [l, setL] = useState<Lote | null>(null);
  const [error, setError] = useState('');

  useIonViewWillEnter(() => {
    getLote(Number(id)).then(setL).catch((e) => setError((e as Error).message));
  });

  const tieneMapa = l?.latitud && l?.longitud;
  const mapa = tieneMapa
    ? 'https://www.openstreetmap.org/export/embed.html?bbox=' +
      (Number(l!.longitud) - 0.01) + ',' + (Number(l!.latitud) - 0.006) + ',' +
      (Number(l!.longitud) + 0.01) + ',' + (Number(l!.latitud) + 0.006) +
      '&layer=mapnik&marker=' + l!.latitud + ',' + l!.longitud
    : '';

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar color="primary">
          <IonButtons slot="start"><IonBackButton defaultHref="/lotes" text="Mis lotes" /></IonButtons>
          <IonTitle>{l ? l.codigo + ' ' + l.producto_nombre : 'Lote'}</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding fondo">
        {!l && !error && <div className="centro"><IonSpinner /></div>}
        {error && <IonText color="danger"><p>{error}</p></IonText>}
        {l && (
          <>
            {l.foto && <img className="foto-detalle" src={l.foto} alt={'Foto del lote ' + l.codigo} />}
            <IonList inset className="sin-margen">
              <IonItem><IonLabel>Estado</IonLabel><IonBadge color={ESTADOS[l.estado].color}>{ESTADOS[l.estado].texto}</IonBadge></IonItem>
              <IonItem><IonLabel>Cantidad</IonLabel><b>{cantidad(l.cantidad, l.unidad)}</b></IonItem>
              <IonItem><IonLabel>Calidad</IonLabel><b>{capital(l.calidad)}</b></IonItem>
              <IonItem><IonLabel>Cosecha</IonLabel><b>{fecha(l.fecha_cosecha)}</b></IonItem>
              {l.observaciones && <IonItem><IonLabel className="ion-text-wrap"><p>Observaciones</p>{l.observaciones}</IonLabel></IonItem>}
            </IonList>
            {tieneMapa ? (
              <iframe className="mapa" title="Ubicación del lote" src={mapa} loading="lazy" />
            ) : (
              <p className="nota">Este lote no tiene ubicación registrada.</p>
            )}
            <p className="nota">
              {l.estado === 'pendiente'
                ? 'El administrador de la cooperativa revisará este lote desde la web.'
                : 'Este lote ya fue revisado por el administrador.'}
            </p>
          </>
        )}
      </IonContent>
    </IonPage>
  );
}
