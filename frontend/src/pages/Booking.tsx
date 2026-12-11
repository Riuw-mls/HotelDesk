import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { ApiError, api, formatKZT, post, type Booking, type HotelDetail, type Quote } from "../lib/api";
import { useAuth } from "../lib/auth";
import { localized, useI18n } from "../lib/i18n";
import { downloadPdf } from "./pdf";

export default function BookingPage() {
  const { roomId } = useParams();
  const [params] = useSearchParams();
  const { t, lang } = useI18n();
  const { user } = useAuth();
  const nav = useNavigate();
  const hotelId = params.get("hotel");
  const [checkIn, setCheckIn] = useState(params.get("check_in") ?? "");
  const [checkOut, setCheckOut] = useState(params.get("check_out") ?? "");
  const [guests, setGuests] = useState(Number(params.get("guests") ?? 1));
  const [promo, setPromo] = useState("");
  const [appliedPromo, setAppliedPromo] = useState<string | null>(null);
  const [requests, setRequests] = useState("");
  const [hotel, setHotel] = useState<HotelDetail | null>(null);
  const [quote, setQuote] = useState<Quote | null>(null);
  const [error, setError] = useState("");
  const [booking, setBooking] = useState<Booking | null>(null);
  const [paid, setPaid] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => { if (hotelId) api<HotelDetail>(`/api/hotels/${hotelId}`).then(setHotel).catch(() => undefined); }, [hotelId]);
  const room = hotel?.rooms.find((r) => String(r.id) === roomId);

  const loadQuote = useCallback(async (code: string | null) => {
    try {
      const q = await post<Quote>("/api/bookings/quote", { room_id: Number(roomId), check_in: checkIn, check_out: checkOut, guests, promo_code: code });
      setQuote(q); setError(""); return true;
    } catch (e) { setQuote(null); setError((e as ApiError).message); return false; }
  }, [roomId, checkIn, checkOut, guests]);
  useEffect(() => { void loadQuote(appliedPromo); }, [loadQuote, appliedPromo]);

  if (!user) return <div className="container section narrow-page"><p className="alert" data-testid="login-required">{t("login_required")}</p><Link className="btn btn-primary" to="/login">{t("login")}</Link></div>;

  const applyPromo = async () => { if (await loadQuote(promo.trim() || null)) setAppliedPromo(promo.trim() || null); };
  const confirm = async () => {
    setBusy(true);
    try {
      setBooking(await post<Booking>("/api/bookings", { room_id: Number(roomId), check_in: checkIn, check_out: checkOut, guests, promo_code: appliedPromo, special_requests: requests }));
      setError("");
    } catch (e) { setError((e as ApiError).message); } finally { setBusy(false); }
  };
  const pay = async (scenario: "success" | "declined") => {
    if (!booking) return;
    setBusy(true);
    try { await post(`/api/bookings/${booking.id}/pay`, { scenario }); setPaid(true); setError(""); }
    catch (e) { setError((e as ApiError).message); } finally { setBusy(false); }
  };

  if (paid && booking) return (
    <div className="container section narrow-page">
      <div className="card success" data-testid="booking-success">
        <h1>✓ {t("booking_confirmed")}</h1>
        <p>Reference: <b data-testid="booking-reference">{booking.reference}</b></p>
        <p>{booking.hotel_name} · {booking.check_in} → {booking.check_out} · {booking.nights} {t("nights")}</p>
        <p className="price big">{formatKZT(booking.total_amount)}</p>
        <div className="actions"><button className="btn btn-ghost" onClick={() => downloadPdf(booking)} data-testid="download-pdf">⬇ {t("download_pdf")}</button><button className="btn btn-primary" onClick={() => nav("/account")}>{t("nav_account")}</button></div>
      </div>
    </div>
  );

  return (
    <div className="container section booking-page">
      <h1>{t("booking_title")}</h1>
      <div className="booking-grid">
        <div className="card">
          <h3>{hotel?.name} {room && <span className="muted">· {localized(room.room_type, "name", lang)} №{room.number}</span>}</h3>
          {!user.email_verified && <p className="alert" data-testid="verify-warning">{t("not_verified")}</p>}
          <div className="date-row">
            <label>{t("check_in")}<input type="date" value={checkIn} onChange={(e) => setCheckIn(e.target.value)} disabled={!!booking} data-testid="book-checkin" /></label>
            <label>{t("check_out")}<input type="date" value={checkOut} onChange={(e) => setCheckOut(e.target.value)} disabled={!!booking} data-testid="book-checkout" /></label>
            <label>{t("guests")}<input type="number" min={1} max={8} value={guests} onChange={(e) => setGuests(Number(e.target.value))} disabled={!!booking} data-testid="book-guests" /></label>
          </div>
          <label>{t("promo_code")}
            <div className="inline"><input value={promo} onChange={(e) => setPromo(e.target.value.toUpperCase())} placeholder="QONAQ10" disabled={!!booking} data-testid="promo-input" /><button className="btn btn-ghost" onClick={applyPromo} disabled={!!booking} data-testid="promo-apply">{t("apply")}</button></div>
          </label>
          <label>{t("special_requests")}<textarea maxLength={500} value={requests} onChange={(e) => setRequests(e.target.value)} disabled={!!booking} data-testid="book-requests" /></label>
          {error && <p className="form-error" role="alert" data-testid="booking-error">{error}</p>}
          {!booking ? (
            <button className="btn btn-accent block" disabled={busy || !quote || !quote.available} onClick={confirm} data-testid="confirm-booking">{t("confirm_booking")}</button>
          ) : (
            <div className="pay-box" data-testid="payment-box">
              <h3>{t("payment_test")}</h3>
              <p className="small muted">{t("payment_note")}</p>
              <p>Reference: <b>{booking.reference}</b> · {t("status")}: <b data-testid="booking-status">{t(`status_${booking.status}`)}</b></p>
              <div className="actions">
                <button className="btn btn-accent" disabled={busy} onClick={() => pay("success")} data-testid="pay-success">{t("pay_success")}</button>
                <button className="btn btn-ghost" disabled={busy} onClick={() => pay("declined")} data-testid="pay-decline">{t("pay_decline")}</button>
              </div>
            </div>
          )}
        </div>
        <aside className="card summary" data-testid="price-summary">
          {quote ? (<>
            <div className="sum-row"><span>{formatKZT(quote.price_per_night)} × {quote.nights} {t("nights")}</span><span data-testid="base-amount">{formatKZT(quote.base_amount)}</span></div>
            {quote.long_stay_percent > 0 && <div className="sum-row muted"><span>{t("long_stay")}</span><span>−{quote.long_stay_percent}%</span></div>}
            {quote.promo_percent > 0 && <div className="sum-row muted"><span>{t("promo_code")} {appliedPromo}</span><span>−{quote.promo_percent}%</span></div>}
            <div className="sum-row"><span>{t("discount")} ({quote.discount_percent}%)</span><span data-testid="discount-amount">−{formatKZT(quote.discount_amount)}</span></div>
            <div className="sum-row total"><span>{t("total")}</span><span data-testid="total-amount">{formatKZT(quote.total_amount)}</span></div>
            {!quote.available && <p className="avail no">{t("unavailable")}</p>}
          </>) : <p className="muted">—</p>}
        </aside>
      </div>
    </div>
  );
}
