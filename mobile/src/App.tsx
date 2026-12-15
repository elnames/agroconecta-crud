import {
  IonApp, IonIcon, IonLabel, IonRouterOutlet, IonSpinner, IonTabBar, IonTabButton, IonTabs, setupIonicReact,
} from '@ionic/react';
import { IonReactRouter } from '@ionic/react-router';
import { addCircleOutline, cloudUploadOutline, listOutline, statsChartOutline } from 'ionicons/icons';
import { Redirect, Route, useHistory } from 'react-router-dom';
import { useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import Detalle from './pages/Detalle';
import Login from './pages/Login';
import MisLotes from './pages/MisLotes';
import Registrar from './pages/Registrar';
import Sincronizar from './pages/Sincronizar';
import Stock from './pages/Stock';

setupIonicReact({ mode: 'md' });

// Navegacion por pestañas, igual que en los mockups de la Sumativa 3
function Pestanas() {
  return (
    <IonTabs>
      <IonRouterOutlet>
        <Route exact path="/lotes" component={MisLotes} />
        <Route exact path="/lotes/:id" component={Detalle} />
        <Route exact path="/registrar" component={Registrar} />
        <Route exact path="/stock" component={Stock} />
        <Route exact path="/sincronizar" component={Sincronizar} />
        <Route exact path="/login"><Redirect to="/lotes" /></Route>
        <Route exact path="/"><Redirect to="/lotes" /></Route>
      </IonRouterOutlet>
      <IonTabBar slot="bottom">
        <IonTabButton tab="lotes" href="/lotes"><IonIcon icon={listOutline} /><IonLabel>Lotes</IonLabel></IonTabButton>
        <IonTabButton tab="registrar" href="/registrar"><IonIcon icon={addCircleOutline} /><IonLabel>Registrar</IonLabel></IonTabButton>
        <IonTabButton tab="stock" href="/stock"><IonIcon icon={statsChartOutline} /><IonLabel>Stock</IonLabel></IonTabButton>
        <IonTabButton tab="sincronizar" href="/sincronizar"><IonIcon icon={cloudUploadOutline} /><IonLabel>Sincronizar</IonLabel></IonTabButton>
      </IonTabBar>
    </IonTabs>
  );
}

// Sin sesion cualquier direccion muestra el ingreso
function IrALogin() {
  const history = useHistory();
  useEffect(() => {
    if (history.location.pathname !== '/login') history.replace('/login');
  }, [history]);
  return <Login />;
}

function Rutas() {
  const { usuario, cargando } = useAuth();
  if (cargando) return <div className="centro alto"><IonSpinner /></div>;
  // con sesion iniciada se usan las pestañas; sin sesion, solo la pantalla de ingreso
  return (
    <IonReactRouter key={usuario ? 'app' : 'login'}>
      {usuario ? <Pestanas /> : <Route path="/" component={IrALogin} />}
    </IonReactRouter>
  );
}

export default function App() {
  return (
    <IonApp>
      <AuthProvider>
        <Rutas />
      </AuthProvider>
    </IonApp>
  );
}
