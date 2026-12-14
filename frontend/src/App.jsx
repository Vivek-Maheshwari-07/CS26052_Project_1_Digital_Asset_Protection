import { BrowserRouter, Routes, Route, NavLink, Navigate, useNavigate, useLocation, Outlet } from 'react-router-dom';
import { lazy, startTransition, Suspense, useContext, useEffect, useRef, useState } from 'react';
import { AuthProvider, AuthContext } from './AuthContext';
import { ToastProvider } from './components/Toast';
import { Logo, IconGrid, IconPlus, IconScan, IconLogout, IconQr } from './components/Icons';
import Register from './pages/Register';
import Check from './pages/Check';
import Dashboard from './pages/Dashboard';
import Evidence from './pages/Evidence';
import Login from './pages/Login';
import Signup from './pages/Signup';
import ForgotPassword from './pages/ForgotPassword';
import Verify from './pages/Verify';
import Landing from './pages/Landing';
import DigitalTwin from './pages/DigitalTwin';
import Booth from './pages/Booth';
import BoothScreen from './pages/BoothScreen';
import MarkOrb from './components/Mark/MarkOrb';
import Splash from './components/Splash';

const Board = lazy(() => import('./pages/Board'));

const FullPageLoader = () => (
    <div className="full-loader"><Logo size={40} /><span className="spinner" /></div>
);

// Booth visitors (guest sessions) can only check images and look at the evidence.
const BOOTH_GUEST_PATHS = /^\/(check|evidence)(\/|$)/;

const ProtectedRoute = () => {
    const { status, user } = useContext(AuthContext);
    const location = useLocation();
    if (status === 'loading') return <FullPageLoader />;
    if (status !== 'authed') return <Navigate to="/login" replace state={{ from: location.pathname }} />;
    if (user?.is_guest && !BOOTH_GUEST_PATHS.test(location.pathname)) return <Navigate to="/check" replace />;
    return <AppShell><Outlet /></AppShell>;
};

const GuestRoute = () => {
    const { status, user } = useContext(AuthContext);
    if (status === 'loading') return <FullPageLoader />;
    if (status === 'authed') return <Navigate to={user?.is_guest ? '/check' : '/dashboard'} replace />;
    return <Outlet />;
};

function UserMenu() {
    const { user, logout } = useContext(AuthContext);
    const navigate = useNavigate();
    const [open, setOpen] = useState(false);
    const ref = useRef(null);

    useEffect(() => {
        const close = (e) => ref.current && !ref.current.contains(e.target) && setOpen(false);
        document.addEventListener('mousedown', close);
        return () => document.removeEventListener('mousedown', close);
    }, []);

    const name = user?.full_name || user?.username || '';
    const initials = name.split(' ').map((p) => p[0]).slice(0, 2).join('').toUpperCase();

    return (
        <div className="user-menu" ref={ref}>
            <button className="avatar" onClick={() => setOpen((o) => !o)} aria-expanded={open} aria-label="Account menu">
                {initials || '?'}
            </button>
            {open && (
                <div className="menu-pop">
                    <div className="menu-user">
                        <span className="avatar avatar-lg">{initials}</span>
                        <div>
                            <strong>{name}</strong>
                            <small>{user?.email || `@${user?.username}`}</small>
                        </div>
                    </div>
                    {/* One transition: a plain logout() would let the protected page's guard send a booth visitor to /login, not /booth. */}
                    <button className="menu-item danger" onClick={() => startTransition(() => { navigate(user?.is_guest ? '/booth' : '/login'); logout(); })}>
                        <IconLogout size={16} /> {user?.is_guest ? 'End session' : 'Log out'}
                    </button>
                </div>
            )}
        </div>
    );
}

function AppShell({ children }) {
    const { user } = useContext(AuthContext);
    const guest = user?.is_guest;
    return (
        <>
            <header className="topbar">
                <div className="topbar-inner">
                    <NavLink to={guest ? '/booth' : '/dashboard'} className="brand"><Logo /> <span>Provenance</span></NavLink>
                    <nav className="nav-pills">
                        {guest ? (
                            <NavLink to="/booth" aria-label="Gallery"><IconGrid size={16} /> <span>Gallery</span></NavLink>
                        ) : (
                            <>
                                <NavLink to="/dashboard" aria-label="Dashboard"><IconGrid size={16} /> <span>Dashboard</span></NavLink>
                                <NavLink to="/works/new" aria-label="Register"><IconPlus size={16} /> <span>Register</span></NavLink>
                            </>
                        )}
                        <NavLink to="/check" aria-label="Check a copy"><IconScan size={16} /> <span>Check a copy</span></NavLink>
                        {!guest && <NavLink to="/booth/screen" title="Phone demo: QR code" aria-label="Phone demo"><IconQr size={16} /> <span>Phone demo</span></NavLink>}
                    </nav>
                    <UserMenu />
                </div>
            </header>
            <main className="app-container">{children}</main>
        </>
    );
}

// Mark listens for its wake word, which makes a phone ask for the microphone: keep it off the booth.
function MarkForMembers() {
    const { user } = useContext(AuthContext);
    const { pathname } = useLocation();
    if (user?.is_guest || pathname === '/booth' || pathname === '/booth/screen' || pathname === '/board') return null;
    return <MarkOrb />;
}

function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
            <Splash />
            <Routes>
                <Route path="/" element={<Landing />} />
                <Route path="/how-it-works" element={<DigitalTwin />} />
                <Route path="/board" element={<Suspense fallback={<FullPageLoader />}><Board /></Suspense>} />
                <Route path="/booth" element={<Booth />} />
                <Route path="/booth/screen" element={<BoothScreen />} />
                <Route path="/digital-twin" element={<Navigate to="/how-it-works" replace />} />
                <Route element={<GuestRoute />}>
                    <Route path="/login" element={<Login />} />
                    <Route path="/signup" element={<Signup />} />
                    <Route path="/forgot-password" element={<ForgotPassword />} />
                </Route>
                <Route element={<ProtectedRoute />}>
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/works/new" element={<Register />} />
                    <Route path="/check" element={<Check />} />
                    <Route path="/check/:checkId" element={<Check />} />
                    <Route path="/evidence/:checkId/:matchWorkId" element={<Evidence />} />
                </Route>
                <Route path="/verify/:workId" element={<Verify />} />
                <Route path="/register" element={<Navigate to="/works/new" replace />} />
                <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
            {/* Mark never touches the microphone unless asked (push to talk, or the "Hey Mark" switch). VITE_ENABLE_MARK=0 hides it. */}
            {import.meta.env.VITE_ENABLE_MARK !== '0' && <MarkForMembers />}
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}

export default App;
