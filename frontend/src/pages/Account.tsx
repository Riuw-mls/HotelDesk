import { useCallback, useEffect, useState } from "react";
import HotelCardView from "../components/HotelCardView";
import { ApiError, api, formatKZT, patch, post, put, type Booking, type HotelCard, type Review } from "../lib/api";
import { useAuth } from "../lib/auth";
import { useI18n } from "../lib/i18n";
import { downloadPdf } from "./pdf";

type Tab = "active" | "history" | "favorites" | "reviews" | "profile";

export default function Account() {
  const { t } = useI18n();
  const { user, refresh } = useAuth();
  const [tab, setTab] = useState<Tab>("active");
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [favs, setFavs] = useState<HotelCard[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [editing, setEditing] = useState<number | null>(null);
  const [dates, setDates] = useState({ check_in: "", check_out: "", guests: 1 });
  const [reviewFor, setReviewFor] = useState<Booking | null>(null);
  const [reviewForm, setReviewForm] = useState({ rating: 9, comment: "" });
  const [msg, setMsg] = useState("");
  const [profile, setProfile] = useState({ full_name: user?.full_name ?? "", phone: user?.phone ?? "" });

  const load = useCallback(() => {
    api<Booking[]>("/api/bookings").then(setBookings).catch(() => undefined);
    api<HotelCard[]>("/api/favorites").then(setFavs).catch(() => undefined);
    api<Review[]>("/api/users/me/reviews").then(setReviews).catch(() => undefined);
  }, []);
  useEffect(load, [load]);
  if (!user) return null;

  const active = bookings.filter((b) => ["pending", "confirmed", "checked_in"].includes(b.status));
  const history = bookings.filter((b) => ["completed", "cancelled"].includes(b.status));
  const act = async (fn: () => Promise<unknown>) => { try { await fn(); setMsg(""); load(); } catch (e) { setMsg((e as ApiError).message); } };

  const row = (b: Booking) => (
    <div key={b.id} className="booking-row card" data-testid="booking-row" data-status={b.status}>
      <div>
        <strong>{b.hotel_name}</strong> <span className="muted small">· {b.city_name} · №{b.room_number}</span>
        <div className="small">{b.check_in} → {b.check_out} · {b.nights} {t("nights")} · {b.guests} {t("guests").toLowerCase()}</div>
        <div className="small muted">Ref: {b.reference}</div>
      </div>
      <div className="right">
        <span className={`status s-${b.status}`} data-testid="booking-status">{t(`status_${b.status}`)}</span>
        <div className="price">{formatKZT(b.total_amount)}</div>
        <div className="actions">
          {b.status === "pending" && <button className="btn btn-accent sm" onClick={() => act(() => post(`/api/bookings/${b.id}/pay`, { scenario: "success" }))} data-testid="pay-btn">{t("pay")}</button>}
          {["pending", "confirmed"].includes(b.status) && <button className="btn btn-ghost sm" onClick={() => { setEditing(b.id); setDates({ check_in: b.check_in, check_out: b.check_out, guests: b.guests }); }} data-testid="edit-btn">{t("change_dates")}</button>}
          {["pending", "confirmed"].includes(b.status) && <button className="btn btn-danger sm" onClick={() => { if (window.confirm(t("confirm_cancel"))) void act(() => post(`/api/bookings/${b.id}/cancel`)); }} data-testid="cancel-btn">{t("cancel_booking")}</button>}
          {["confirmed", "checked_in", "completed"].includes(b.status) && <button className="btn btn-ghost sm" onClick={() => downloadPdf(b)} data-testid="pdf-btn">PDF</button>}
          {["confirmed", "completed"].includes(b.status) && !reviews.some((r) => r.hotel_id === b.hotel_id) && <button className="btn btn-ghost sm" onClick={() => setReviewFor(b)} data-testid="review-btn">{t("leave_review")}</button>}
        </div>
      </div>
      {editing === b.id && (
        <div className="edit-row" data-testid="edit-form">
          <input type="date" value={dates.check_in} onChange={(e) => setDates({ ...dates, check_in: e.target.value })} data-testid="edit-checkin" />
          <input type="date" value={dates.check_out} onChange={(e) => setDates({ ...dates, check_out: e.target.value })} data-testid="edit-checkout" />
          <input type="number" min={1} max={8} value={dates.guests} onChange={(e) => setDates({ ...dates, guests: Number(e.target.value) })} />
          <button className="btn btn-primary sm" onClick={() => act(async () => { await put(`/api/bookings/${b.id}`, dates); setEditing(null); })} data-testid="edit-save">{t("save")}</button>
        </div>
      )}
    </div>
  );

  return (
    <div className="container section account">
      <div className="account-head">
        <div className="avatar">{user.full_name.slice(0, 1)}</div>
        <div><h1 data-testid="account-name">{user.full_name}</h1><p className="muted">{user.email} · <span className={user.email_verified ? "avail ok" : "avail no"}>{user.email_verified ? t("verified") : t("not_verified")}</span></p></div>
      </div>
      <div className="tabs" role="tablist">
        {(["active", "history", "favorites", "reviews", "profile"] as Tab[]).map((k) => (
          <button key={k} role="tab" aria-selected={tab === k} className={tab === k ? "tab active" : "tab"} onClick={() => setTab(k)} data-testid={`tab-${k}`}>
            {t(k === "active" ? "active_bookings" : k === "favorites" ? "favorites" : k === "reviews" ? "my_reviews" : k === "profile" ? "profile" : "history")}
          </button>
        ))}
      </div>
      {msg && <p className="form-error" role="alert" data-testid="account-error">{msg}</p>}
      {tab === "active" && (active.length ? active.map(row) : <p className="empty">{t("empty")}</p>)}
      {tab === "history" && (history.length ? history.map(row) : <p className="empty">{t("empty")}</p>)}
      {tab === "favorites" && (favs.length ? <div className="grid">{favs.map((h) => <HotelCardView key={h.id} hotel={h} />)}</div> : <p className="empty">{t("empty")}</p>)}
      {tab === "reviews" && (reviews.length ? reviews.map((r) => <div key={r.id} className="review card"><span className="rating">{r.rating}</span><p>{r.comment}</p></div>) : <p className="empty">{t("empty")}</p>)}
      {tab === "profile" && (
        <div className="card narrow-page" data-testid="profile-form">
          <label>{t("full_name")}<input value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} data-testid="profile-name" /></label>
          <label>{t("phone")}<input value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} /></label>
          <button className="btn btn-primary" onClick={() => act(async () => { await patch("/api/users/me", { full_name: profile.full_name, phone: profile.phone || null }); await refresh(); })} data-testid="profile-save">{t("save")}</button>
        </div>
      )}
      {reviewFor && (
        <div className="modal" role="dialog" aria-modal="true">
          <div className="card">
            <h3>{t("leave_review")}: {reviewFor.hotel_name}</h3>
            <label>Rating (1–10)<input type="number" min={1} max={10} value={reviewForm.rating} onChange={(e) => setReviewForm({ ...reviewForm, rating: Number(e.target.value) })} data-testid="review-rating" /></label>
            <label>Comment<textarea value={reviewForm.comment} onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })} data-testid="review-comment" /></label>
            <div className="actions">
              <button className="btn btn-primary" onClick={() => act(async () => { await post(`/api/hotels/${reviewFor.hotel_id}/reviews`, reviewForm); setReviewFor(null); })} data-testid="review-submit">{t("save")}</button>
              <button className="btn btn-ghost" onClick={() => setReviewFor(null)}>✕</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
