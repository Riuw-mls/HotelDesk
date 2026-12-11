import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { useI18n, type Lang } from "../lib/i18n";

export default function Layout() {
  const { t, lang, setLang } = useI18n();
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const nav = useNavigate();
  return (
    <div className="app">
      <header className="header">
        <div className="container header-inner">
          <Link to="/" className="logo" data-testid="logo">
            <svg viewBox="0 0 64 64" width="30" height="30" aria-hidden><rect width="64" height="64" rx="14" fill="#0e2a47" /><path d="M14 44 L32 16 L50 44 Z" fill="none" stroke="#2bb5a8" strokeWidth="5" strokeLinejoin="round" /><circle cx="32" cy="36" r="5" fill="#f4ede1" /></svg>
            <span>Qonaq<b>Hub</b></span>
          </Link>
          <button className="burger" aria-label="menu" aria-expanded={open} onClick={() => setOpen(!open)}>☰</button>
          <nav className={open ? "nav open" : "nav"} onClick={() => setOpen(false)}>
            <NavLink to="/hotels" data-testid="nav-hotels">{t("nav_hotels")}</NavLink>
            <a href="/#destinations">{t("nav_destinations")}</a>
            <a href="/#offers">{t("nav_offers")}</a>
            {user && <NavLink to="/account" data-testid="nav-account">{t("nav_account")}</NavLink>}
            {user?.role === "admin" && <NavLink to="/admin" data-testid="nav-admin">{t("nav_admin")}</NavLink>}
          </nav>
          <div className="header-actions">
            <select aria-label="language" data-testid="lang-select" value={lang} onChange={(e) => setLang(e.target.value as Lang)} className="lang">
              <option value="kk">ҚАЗ</option><option value="ru">РУС</option><option value="en">ENG</option>
            </select>
            {user ? (
              <button className="btn btn-ghost" data-testid="logout-btn" onClick={async () => { await logout(); nav("/"); }}>{t("logout")}</button>
            ) : (
              <>
                <Link className="btn btn-ghost" to="/login" data-testid="login-link">{t("login")}</Link>
                <Link className="btn btn-primary" to="/register" data-testid="register-link">{t("register")}</Link>
              </>
            )}
          </div>
        </div>
      </header>
      <main><Outlet /></main>
      <footer className="footer">
        <div className="container footer-inner">
          <div>
            <div className="logo light"><span>Qonaq<b>Hub</b></span></div>
            <p className="small">{t("demo_notice")}</p>
          </div>
          <div className="small">© 2026 QonaqHub · Мелс Фариза, АЖ-43<br />Астана · Алматы · Шымкент · Ақтау · Түркістан · Қарағанды · Көкшетау · Бурабай</div>
        </div>
      </footer>
    </div>
  );
}
