import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { ApiError, post, type User } from "../lib/api";
import { useAuth } from "../lib/auth";
import { useI18n } from "../lib/i18n";

const EMAIL_RE = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

export function Login() {
  const { t } = useI18n();
  const { login } = useAuth();
  const nav = useNavigate();
  const loc = useLocation() as { state?: { from?: string } };
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!email || !password) return setError(t("required"));
    if (!EMAIL_RE.test(email)) return setError(t("invalid_email"));
    try {
      const user = await login(email, password);
      nav(loc.state?.from ?? (user.role === "admin" ? "/admin" : "/account"));
    } catch (err) { setError((err as ApiError).message === "NETWORK" ? t("error_network") : (err as ApiError).message); }
  };
  return (
    <div className="container auth-page">
      <form className="card auth-card" onSubmit={submit} noValidate data-testid="login-form">
        <h1>{t("login")}</h1>
        <label>{t("email")}<input type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} data-testid="login-email" /></label>
        <label>{t("password")}<input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} data-testid="login-password" /></label>
        {error && <p className="form-error" role="alert" data-testid="login-error">{error}</p>}
        <button className="btn btn-primary block" type="submit" data-testid="login-submit">{t("login")}</button>
        <p className="small">{t("no_account")} <Link to="/register">{t("register")}</Link></p>
      </form>
    </div>
  );
}

export function Register() {
  const { t, lang } = useI18n();
  const { login, refresh } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ full_name: "", email: "", phone: "", password: "" });
  const [error, setError] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const upd = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!form.full_name || !form.email || !form.password) return setError(t("required"));
    if (!EMAIL_RE.test(form.email)) return setError(t("invalid_email"));
    if (form.password.length < 8 || !/[A-Z]/.test(form.password) || !/[a-z]/.test(form.password) || !/\d/.test(form.password)) return setError(t("password_hint"));
    try {
      const res = await post<{ user: User; verification_token: string | null }>("/api/auth/register", { ...form, phone: form.phone || null, preferred_language: lang });
      await login(form.email, form.password);
      setToken(res.verification_token);
      setError("");
    } catch (err) { setError((err as ApiError).message); }
  };
  const verify = async () => {
    if (!token) return;
    await post("/api/auth/verify-email", { token });
    await refresh();
    setDone(true);
    setTimeout(() => nav("/hotels"), 600);
  };
  if (token !== null || done) return (
    <div className="container auth-page"><div className="card auth-card" data-testid="verify-step">
      <h1>{t("verify_title")}</h1>
      <p className="small muted">{t("verify_demo")}</p>
      {done ? <p className="avail ok" data-testid="verified-msg">✓ {t("verified")}</p>
        : <button className="btn btn-accent block" onClick={verify} data-testid="verify-btn">{t("verify_btn")}</button>}
    </div></div>
  );
  return (
    <div className="container auth-page">
      <form className="card auth-card" onSubmit={submit} noValidate data-testid="register-form">
        <h1>{t("register")}</h1>
        <label>{t("full_name")}<input value={form.full_name} onChange={upd("full_name")} data-testid="reg-name" /></label>
        <label>{t("email")}<input type="email" value={form.email} onChange={upd("email")} data-testid="reg-email" /></label>
        <label>{t("phone")}<input value={form.phone} onChange={upd("phone")} placeholder="+7 7xx xxx xx xx" data-testid="reg-phone" /></label>
        <label>{t("password")}<input type="password" autoComplete="new-password" value={form.password} onChange={upd("password")} data-testid="reg-password" /><span className="hint">{t("password_hint")}</span></label>
        {error && <p className="form-error" role="alert" data-testid="register-error">{error}</p>}
        <button className="btn btn-primary block" type="submit" data-testid="register-submit">{t("register")}</button>
        <p className="small">{t("have_account")} <Link to="/login">{t("login")}</Link></p>
      </form>
    </div>
  );
}
