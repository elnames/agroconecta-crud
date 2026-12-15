import { IonButton, IonContent, IonInput, IonPage, IonSpinner, IonText } from '@ionic/react';
import { FormEvent, useState } from 'react';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const { entrar } = useAuth();
  const [usuario, setUsuario] = useState('');
  const [clave, setClave] = useState('');
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);

  const enviar = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setEnviando(true);
    try {
      // al cambiar el usuario la app pasa sola a las pestañas
      await entrar(usuario.trim(), clave);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <IonPage>
      <IonContent className="ion-padding login">
        <div className="logo">AC</div>
        <h1 className="titulo">AgroConecta</h1>
        <p className="sub">Cooperativa Valle Verde</p>
        <form onSubmit={enviar}>
          <IonInput label="Usuario" labelPlacement="stacked" fill="outline" autocapitalize="off"
            value={usuario} onIonInput={(e) => setUsuario(e.detail.value || '')} required />
          <IonInput className="mt" label="Contraseña" labelPlacement="stacked" fill="outline" type="password"
            value={clave} onIonInput={(e) => setClave(e.detail.value || '')} required />
          {error && <IonText color="danger"><p>{error}</p></IonText>}
          <IonButton expand="block" type="submit" className="mt grande" disabled={enviando}>
            {enviando ? <IonSpinner name="dots" /> : 'Ingresar'}
          </IonButton>
        </form>
        <p className="nota">La sesión queda guardada para trabajar sin conexión en terreno.</p>
        <p className="nota">Usuario de prueba: productor / cosecha2026</p>
      </IonContent>
    </IonPage>
  );
}
