import { useCallback, useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ApiError, api, del, formatKZT, patch, post, type AuditLog, type Booking, type BookingStatus, type City, type HotelCard, type Review, type User } from "../lib/api";
import { useI18n } from "../lib/i18n";

type Stats = { users: number; hotels: number; rooms: number; bookings: number; revenue_total: string; reviews: number; bookings_by_status: Record<string, number>; data_note: string };
type Tab = "dashboard" | "hotels" | "bookings" | "users" | "reviews" | "audit";
const COLORS = ["#0e2a47", "#2bb5a8", "#d39a5c", "#7c8db5", "#c8553d"];
const NEXT: Record<BookingStatus, BookingStatus[]> = { pending: ["confirmed", "cancelled"], confirmed: ["checked_in", "cancelled"], checked_in: ["completed"], completed: [], cancelled: [] };

export default function Admin() {
  const { t } = useI18n();
  const [tab, setTab] = useState<Tab>("dashboard");
  const [stats, setStats] = useState<Stats | null>(null);
  const [revenue, setRevenue] = useState<{ month: string; revenue: number; bookings: number }[]>([]);
  const [occ, setOcc] = useState<{ city: string; occupancy_percent: number }[]>([]);
  const [hotels, setHotels] = useState<HotelCard[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [cities, setCities] = useState<City[]>([]);
  const [msg, setMsg] = useState("");
  const [newHotel, setNewHotel] = useState({ name: "", city_id: 1, stars: 3, address: "" });
  const [newRoom, setNewRoom] = useState({ hotel_id: 1, room_type_code: "standard", number: "", capacity: 2, price_per_night: 20000 });

  const load = useCallback(() => {
    api<Stats>("/api/admin/stats").then(setStats).catch(() => undefined);
    api<typeof revenue>("/api/admin/revenue").then(setRevenue).catch(() => undefined);
    api<typeof occ>("/api/admin/occupancy").then(setOcc).catch(() => undefined);
    api<HotelCard[]>("/api/admin/hotels").then(setHotels).catch(() => undefined);
    api<Booking[]>("/api/admin/bookings?limit=100").then(setBookings).catch(() => undefined);
    api<User[]>("/api/admin/users").then(setUsers).catch(() => undefined);
    api<Review[]>("/api/admin/reviews").then(setReviews).catch(() => undefined);
    api<AuditLog[]>("/api/admin/audit-logs?limit=100").then(setLogs).catch(() => undefined);
    api<City[]>("/api/cities").then(setCities).catch(() => undefined);
  }, []);
  useEffect(load, [load]);
  const act = async (fn: () => Promise<unknown>) => { try { await fn(); setMsg(""); load(); } catch (e) { setMsg((e as ApiError).message); } };
  const pie = stats ? Object.entries(stats.bookings_by_status).map(([name, value]) => ({ name, value })) : [];

  return (
    <div className="container section admin">
      <h1 data-testid="admin-title">{t("nav_admin")} · QonaqHub</h1>
      <div className="tabs">
        {(["dashboard", "hotels", "bookings", "users", "reviews", "audit"] as Tab[]).map((k) => (
          <button key={k} className={tab === k ? "tab active" : "tab"} onClick={() => setTab(k)} data-testid={`admin-tab-${k}`}>{k === "dashboard" ? t("stats") : k === "audit" ? t("audit") : t(k)}</button>
        ))}
      </div>
      {msg && <p className="form-error" role="alert" data-testid="admin-error">{msg}</p>}
      {tab === "dashboard" && stats && (<>
        <div className="kpis">
          <div className="kpi"><span>{t("users")}</span><b data-testid="kpi-users">{stats.users}</b></div>
          <div className="kpi"><span>{t("hotels")}</span><b>{stats.hotels}</b></div>
          <div className="kpi"><span>{t("rooms")}</span><b>{stats.rooms}</b></div>
          <div className="kpi"><span>{t("bookings")}</span><b data-testid="kpi-bookings">{stats.bookings}</b></div>
          <div className="kpi wide"><span>{t("revenue")}</span><b>{formatKZT(stats.revenue_total)}</b></div>
        </div>
        <p className="small muted">{stats.data_note}</p>
        <div className="charts">
          <div className="card"><h3>{t("revenue")}</h3><ResponsiveContainer width="100%" height={260}><LineChart data={revenue}><CartesianGrid strokeDasharray="3 3" stroke="#e8e2d6" /><XAxis dataKey="month" fontSize={11} /><YAxis fontSize={11} tickFormatter={(v) => `${Math.round(v / 1e6)}M`} /><Tooltip formatter={(v) => formatKZT(Number(v))} /><Line type="monotone" dataKey="revenue" stroke="#2bb5a8" strokeWidth={3} dot={false} /></LineChart></ResponsiveContainer></div>
          <div className="card"><h3>{t("occupancy")}</h3><ResponsiveContainer width="100%" height={260}><BarChart data={occ}><CartesianGrid strokeDasharray="3 3" stroke="#e8e2d6" /><XAxis dataKey="city" fontSize={11} /><YAxis unit="%" fontSize={11} /><Tooltip /><Bar dataKey="occupancy_percent" fill="#0e2a47" radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></div>
          <div className="card"><h3>{t("bookings")} / {t("status")}</h3><ResponsiveContainer width="100%" height={260}><PieChart><Pie data={pie} dataKey="value" nameKey="name" outerRadius={95} label>{pie.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer></div>
        </div>
      </>)}
      {tab === "hotels" && (<>
        <div className="card admin-form">
          <h3>{t("add_hotel")}</h3>
          <input placeholder={t("name")} value={newHotel.name} onChange={(e) => setNewHotel({ ...newHotel, name: e.target.value })} data-testid="new-hotel-name" />
          <select value={newHotel.city_id} onChange={(e) => setNewHotel({ ...newHotel, city_id: Number(e.target.value) })}>{cities.map((c) => <option key={c.id} value={c.id}>{c.name_kk}</option>)}</select>
          <input type="number" min={1} max={5} value={newHotel.stars} onChange={(e) => setNewHotel({ ...newHotel, stars: Number(e.target.value) })} />
          <input placeholder={t("address")} value={newHotel.address} onChange={(e) => setNewHotel({ ...newHotel, address: e.target.value })} data-testid="new-hotel-address" />
          <button className="btn btn-primary" onClick={() => act(() => post("/api/admin/hotels", { ...newHotel, amenity_codes: ["wifi"] }))} data-testid="new-hotel-submit">{t("add_hotel")}</button>
        </div>
        <div className="card admin-form">
          <h3>{t("add_room")}</h3>
          <select value={newRoom.hotel_id} onChange={(e) => setNewRoom({ ...newRoom, hotel_id: Number(e.target.value) })}>{hotels.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}</select>
          <select value={newRoom.room_type_code} onChange={(e) => setNewRoom({ ...newRoom, room_type_code: e.target.value })}>{["standard", "deluxe", "family", "suite"].map((c) => <option key={c}>{c}</option>)}</select>
          <input placeholder="№" value={newRoom.number} onChange={(e) => setNewRoom({ ...newRoom, number: e.target.value })} />
          <input type="number" value={newRoom.price_per_night} onChange={(e) => setNewRoom({ ...newRoom, price_per_night: Number(e.target.value) })} />
          <button className="btn btn-primary" onClick={() => act(() => post("/api/admin/rooms", newRoom))}>{t("add_room")}</button>
        </div>
        <table className="table" data-testid="admin-hotels-table"><thead><tr><th>ID</th><th>{t("name")}</th><th>{t("city")}</th><th>★</th><th>Rating</th><th>{t("from")}</th><th>{t("actions")}</th></tr></thead><tbody>
          {hotels.map((h) => <tr key={h.id}><td>{h.id}</td><td>{h.name}</td><td>{h.city.name_kk}</td><td>{h.stars}</td><td>{h.rating}</td><td>{formatKZT(h.min_price)}</td>
            <td><button className="btn btn-ghost sm" onClick={() => act(() => patch(`/api/admin/hotels/${h.id}`, { is_featured: !h.is_featured }))}>{h.is_featured ? "★ featured" : "☆ feature"}</button>
              <button className="btn btn-danger sm" onClick={() => { if (window.confirm(`${t("hide")} ${h.name}?`)) void act(() => del(`/api/admin/hotels/${h.id}`)); }}>{t("hide")}</button></td></tr>)}
        </tbody></table>
      </>)}
      {tab === "bookings" && (
        <table className="table" data-testid="admin-bookings-table"><thead><tr><th>Ref</th><th>{t("hotels")}</th><th>{t("check_in")}</th><th>{t("nights")}</th><th>{t("total")}</th><th>{t("status")}</th><th>{t("actions")}</th></tr></thead><tbody>
          {bookings.map((b) => <tr key={b.id} data-testid="admin-booking-row"><td>{b.reference}</td><td>{b.hotel_name}</td><td>{b.check_in}</td><td>{b.nights}</td><td>{formatKZT(b.total_amount)}</td><td><span className={`status s-${b.status}`}>{t(`status_${b.status}`)}</span></td>
            <td>{NEXT[b.status].map((s) => <button key={s} className="btn btn-ghost sm" onClick={() => act(() => patch(`/api/admin/bookings/${b.id}/status`, { status: s }))} data-testid={`set-${s}`}>→ {t(`status_${s}`)}</button>)}</td></tr>)}
        </tbody></table>
      )}
      {tab === "users" && (
        <table className="table" data-testid="admin-users-table"><thead><tr><th>ID</th><th>{t("full_name")}</th><th>Email</th><th>{t("role")}</th><th>{t("status")}</th><th>{t("actions")}</th></tr></thead><tbody>
          {users.map((u) => <tr key={u.id}><td>{u.id}</td><td>{u.full_name}</td><td>{u.email}</td><td>{u.role}</td><td>{u.is_active ? "active" : "blocked"}</td>
            <td><button className="btn btn-ghost sm" onClick={() => act(() => patch(`/api/admin/users/${u.id}`, { is_active: !u.is_active }))}>{u.is_active ? t("block") : t("unblock")}</button></td></tr>)}
        </tbody></table>
      )}
      {tab === "reviews" && (
        <table className="table"><thead><tr><th>ID</th><th>Hotel</th><th>Author</th><th>★</th><th>Comment</th><th></th></tr></thead><tbody>
          {reviews.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.hotel_id}</td><td>{r.author}</td><td>{r.rating}</td><td>{r.comment}</td>
            <td><button className="btn btn-danger sm" onClick={() => { if (window.confirm(t("delete") + "?")) void act(() => del(`/api/admin/reviews/${r.id}`)); }}>{t("delete")}</button></td></tr>)}
        </tbody></table>
      )}
      {tab === "audit" && (
        <table className="table" data-testid="audit-table"><thead><tr><th>#</th><th>Time</th><th>User</th><th>Action</th><th>Entity</th><th>IP</th></tr></thead><tbody>
          {logs.map((l) => <tr key={l.id}><td>{l.id}</td><td>{new Date(l.created_at).toLocaleString()}</td><td>{l.user_id ?? "—"}</td><td><code>{l.action}</code></td><td>{l.entity} {l.entity_id}</td><td>{l.ip_address}</td></tr>)}
        </tbody></table>
      )}
    </div>
  );
}
