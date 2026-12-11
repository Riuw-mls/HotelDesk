import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation } from "react-router-dom";
import type { ReactNode } from "react";
import Layout from "./components/Layout";
import { AuthProvider, useAuth } from "./lib/auth";
import { I18nProvider, useI18n } from "./lib/i18n";
import Account from "./pages/Account";
import Admin from "./pages/Admin";
import { Login, Register } from "./pages/Auth";
import BookingPage from "./pages/Booking";
import Home from "./pages/Home";
import HotelPage from "./pages/HotelPage";
import Hotels from "./pages/Hotels";
import "./styles.css";

function Protected({ children, role }: { children: ReactNode; role?: "admin" }) {
  const { user, ready } = useAuth();
  const loc = useLocation();
  if (!ready) return null;
  if (!user) return <Navigate to="/login" replace state={{ from: loc.pathname + loc.search }} />;
  if (role && user.role !== role) return <Navigate to="/" replace />;
  return <>{children}</>;
}

function NotFound() {
  const { t } = useI18n();
  return <div className="container section center" data-testid="not-found"><h1>404</h1><p>{t("not_found")}</p><Link className="btn btn-primary" to="/">{t("go_home")}</Link></div>;
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <I18nProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<Layout />}>
              <Route index element={<Home />} />
              <Route path="hotels" element={<Hotels />} />
              <Route path="hotels/:id" element={<HotelPage />} />
              <Route path="book/:roomId" element={<Protected><BookingPage /></Protected>} />
              <Route path="login" element={<Login />} />
              <Route path="register" element={<Register />} />
              <Route path="account" element={<Protected><Account /></Protected>} />
              <Route path="admin" element={<Protected role="admin"><Admin /></Protected>} />
              <Route path="*" element={<NotFound />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </I18nProvider>
  </StrictMode>,
);
