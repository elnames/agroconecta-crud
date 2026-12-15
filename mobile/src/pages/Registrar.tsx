import {
  IonButton, IonContent, IonHeader, IonIcon, IonInput, IonPage, IonSelect, IonSelectOption, IonSpinner,
  IonTextarea, IonTitle, IonToolbar, useIonRouter, useIonToast, useIonViewWillEnter,
} from '@ionic/react';
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera';
import { cameraOutline, locateOutline } from 'ionicons/icons';
import { useState } from 'react';
import { crearLote, NuevoLote, Producto, productos as getProductos, SinConexion } from '../services/api';
import { encolar } from '../services/cola';
import { obtenerUbicacion, Ubicacion } from '../services/ubicacion';

const hoy = () => new Date().toLocaleDateString('sv-SE'); // AAAA-MM-DD en hora local

export default function Registrar() {
  const router = useIonRouter();
  const [toast] = useIonToast();
  const [productos, setProductos] = useState<Producto[]>([]);
  const [producto, setProducto] = useState<number | null>(null);
  const [cant, setCant] = useState('');
  const [calidad, setCalidad] = useState('primera');
  const [fechaCosecha, setFechaCosecha] = useState(hoy());
  const [obs, setObs] = useState('');
  const [foto, setFoto] = useState<string | null>(null);
  const [ubic, setUbic] = useState<Ubicacion | null>(null);
  const [ubicMsg, setUbicMsg] = useState('Buscando ubicación...');
  const [guardando, setGuardando] = useState(false);

  const leerUbicacion = async () => {
    setUbicMsg('Buscando ubicación...');
    try {
      const u = await obtenerUbicacion();
      setUbic(u);
      setUbicMsg('');
    } catch {
      setUbic(null);
      setUbicMsg('No se pudo leer el GPS. El lote se guarda sin coordenadas.');
    }
  };

  useIonViewWillEnter(() => {
    getProductos()
      .then((p) => { setProductos(p); localStorage.setItem('productos', JSON.stringify(p)); })
      // sin señal se usa la ultima lista de productos descargada
      .catch(() => setProductos(JSON.parse(localStorage.getItem('productos') || '[]')));
    leerUbicacion();
  });

  const tomarFoto = async () => {
    try {
      const f = await Camera.getPhoto({
        quality: 60, width: 1024, resultType: CameraResultType.DataUrl,
        source: CameraSource.Prompt, promptLabelHeader: 'Foto del lote',
        promptLabelPhoto: 'Elegir de la galería', promptLabelPicture: 'Tomar foto',
      });
      setFoto(f.dataUrl || null);
    } catch {
      /* el usuario cancelo */
    }
  };

  const limpiar = () => { setCant(''); setObs(''); setFoto(null); setProducto(null); setCalidad('primera'); setFechaCosecha(hoy()); };

  const guardar = async () => {
    if (!producto || !cant || Number(cant) <= 0 || !foto) {
      toast({ message: 'Falta el producto, una cantidad mayor a 0 o la foto.', duration: 2500, color: 'warning' });
      return;
    }
    const nuevo: NuevoLote = {
      producto, cantidad: cant, calidad, fecha_cosecha: fechaCosecha, observaciones: obs,
      latitud: ubic?.lat ?? null, longitud: ubic?.lng ?? null, foto,
    };
    setGuardando(true);
    try {
      const l = await crearLote(nuevo);
      toast({ message: 'Lote ' + l.codigo + ' registrado. Queda pendiente de validación.', duration: 2500, color: 'success' });
      limpiar();
      router.push('/lotes/' + l.id, 'forward', 'replace');
    } catch (e) {
      if (e instanceof SinConexion) {
        // sin señal el lote queda guardado en el telefono (mejora M4)
        await encolar(nuevo, productos.find((p) => p.id === producto)?.name || 'Producto');
        toast({ message: 'Sin conexión: el lote quedó guardado y se enviará al sincronizar.', duration: 3000, color: 'medium' });
        limpiar();
        router.push('/sincronizar', 'forward');
      } else {
        toast({ message: (e as Error).message, duration: 3000, color: 'danger' });
      }
    } finally {
      setGuardando(false);
    }
  };

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar color="primary">
          <IonTitle>Registrar lote</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding fondo">
        <button type="button" className={'foto' + (foto ? ' con-foto' : '')} onClick={tomarFoto}
          style={foto ? { backgroundImage: 'url(' + foto + ')' } : undefined}>
          {!foto && <><IonIcon icon={cameraOutline} /><span>Tomar foto del lote</span></>}
          {foto && <span className="cambiar">Cambiar foto</span>}
        </button>
        <div className={'gps' + (ubic ? '' : ' gps-off')} onClick={leerUbicacion}>
          <IonIcon icon={locateOutline} />{' '}
          {ubic ? 'Ubicación del GPS: ' + ubic.lat.toFixed(4) + ', ' + ubic.lng.toFixed(4) + ' (precisión ' + Math.round(ubic.precision) + ' m)' : ubicMsg}
        </div>
        <IonSelect className="mt" label="Producto" labelPlacement="stacked" fill="outline" interface="action-sheet"
          placeholder="Elige un producto" value={producto} onIonChange={(e) => setProducto(e.detail.value)}>
          {productos.map((p) => <IonSelectOption key={p.id} value={p.id}>{p.name} ({p.unidad})</IonSelectOption>)}
        </IonSelect>
        <div className="fila mt">
          <IonInput label="Cantidad" labelPlacement="stacked" fill="outline" type="number" inputmode="decimal" min="0.01"
            value={cant} onIonInput={(e) => setCant(e.detail.value || '')} />
          <IonSelect label="Calidad" labelPlacement="stacked" fill="outline" interface="popover"
            value={calidad} onIonChange={(e) => setCalidad(e.detail.value)}>
            <IonSelectOption value="primera">Primera</IonSelectOption>
            <IonSelectOption value="segunda">Segunda</IonSelectOption>
            <IonSelectOption value="descarte">Descarte</IonSelectOption>
          </IonSelect>
        </div>
        <IonInput className="mt" label="Fecha de cosecha" labelPlacement="stacked" fill="outline" type="date"
          value={fechaCosecha} max={hoy()} onIonInput={(e) => setFechaCosecha(e.detail.value || hoy())} />
        <IonTextarea className="mt" label="Observaciones (opcional)" labelPlacement="stacked" fill="outline" rows={2}
          value={obs} onIonInput={(e) => setObs(e.detail.value || '')} />
        <IonButton expand="block" className="mt grande" onClick={guardar} disabled={guardando}>
          {guardando ? <IonSpinner name="dots" /> : 'Guardar lote'}
        </IonButton>
      </IonContent>
    </IonPage>
  );
}
