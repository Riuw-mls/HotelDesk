import { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import HotelArt from "../components/HotelArt";
import Stars from "../components/Stars";
import { api, del, formatKZT, isoDate, post, type HotelCard, type HotelDetail } from "../lib/api";
import { useAuth } from "../lib/auth";
import { localized, useI18n } from "../lib/i18n";

export default function HotelPage() {
  const { id } = useParams();
  const [params, setParams] = useSearchParams();
  const { t, lang } = useI18n();
  const { user } = useAuth();
  const nav = useNavigate();
  const [hotel, setHotel] = useState<HotelDetail | null>(null);
  const [fav, setFav] = useState(false);
  const [error, setError] = useState("");
  const checkIn = params.get("check_in") ?? isoDate(14);
  const checkOut = params.get("check_out") ?? isoDate(16);
  const guests = Number(params.get("guests") ?? 2);

  useEffect(() => {
    let current = true; // BUG-007 pattern: drop responses for outdated dates
    const ctrl = new AbortController();
    api<HotelDetail>(`/api/hotels/${id}?check_in=${checkIn}&check_out=${checkOut}`, { signal: ctrl.signal })
      .then((h) => { if (current) setHotel(h); })
      .catch((e: Error & { status?: number }) => { if (current) setError(e.status === 404 ? t("not_found") : t("error_network")); });
    return () => { current = false; ctrl.abort(); };
  }, [id, checkIn, checkOut]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (user) api<HotelCard[]>("/api/favorites").then((f) => setFav(f.some((h) => String(h.id) === id))).catch(() => undefined);
  }, [user, id]);

  if (error) return <div className="container section"><p className="alert" data-testid="hotel-error">{error}</p><Link to="/hotels">← {t("nav_hotels")}</Link></div>;
  if (!hotel) return <div className="container section muted">{t("loading")}</div>;

  const setDate = (k: string, v: string) => { const n = new URLSearchParams(params); n.set(k, v); setParams(n, { replace: true }); };
  const toggleFav = async () => {
    if (!user) return nav("/login");
    if (fav) await del(`/api/favorites/${hotel.id}`); else await post(`/api/favorites/${hotel.id}`);
    setFav(!fav);
  };
  return (
    <div className="container hotel-page">
      <div className="gallery">
        <HotelArt style={hotel.art_style} seed={hotel.id} className="g-main" label={hotel.name} />
        <HotelArt style={hotel.art_style} seed={hotel.id + 100} className="g-side" />
        <HotelArt style={hotel.art_style} seed={hotel.id + 200} className="g-side" />
      </div>
      <div className="hotel-head">
        <div>
          <Stars n={hotel.stars} />
          <h1 data-testid="hotel-title">{hotel.name}</h1>
          <p className="muted" data-testid="hotel-address">📍 {hotel.address} · {localized(hotel.city, "name", lang)}</p>
        </div>
        <div className="hotel-score">
          <span className="rating big">{Number(hotel.rating).toFixed(1)}</span>
          <span className="muted small">{hotel.reviews_count} {t("reviews")}</span>
          <button className={fav ? "btn btn-ghost on" : "btn btn-ghost"} onClick={toggleFav} data-testid="fav-btn">{fav ? `♥ ${t("in_favorite")}` : `♡ ${t("add_favorite")}`}</button>
        </div>
      </div>
      <div className="hotel-grid">
        <div>
          <section className="card"><h2>{t("about")}</h2><p>{localized(hotel, "description", lang)}</p></section>
          <section className="card"><h2>{t("amenities")}</h2>
            <div className="chips">{hotel.amenities.map((a) => <span key={a.code} className="chip">{localized(a, "name", lang)}</span>)}
              {hotel.breakfast_included && <span className="chip">☕ {t("breakfast")}</span>}</div>
          </section>
          <section className="card" id="rooms"><h2>{t("rooms")}</h2>
            <div className="date-row">
              <label>{t("check_in")}<input type="date" value={checkIn} min={isoDate(0)} onChange={(e) => setDate("check_in", e.target.value)} data-testid="hotel-checkin" /></label>
              <label>{t("check_out")}<input type="date" value={checkOut} min={isoDate(1)} onChange={(e) => setDate("check_out", e.target.value)} data-testid="hotel-checkout" /></label>
              <label>{t("guests")}<input type="number" min={1} max={8} value={guests} onChange={(e) => setDate("guests", e.target.value)} data-testid="hotel-guests" /></label>
            </div>
            <table className="rooms-table"><tbody>
              {hotel.rooms.map((r) => (
                <tr key={r.id} data-testid="room-row">
                  <td><strong>{localized(r.room_type, "name", lang)}</strong><div className="muted small">№{r.number} · {r.size_m2} m² · {t("capacity")}: {r.capacity}</div></td>
                  <td className="price">{formatKZT(r.price_per_night)}<span className="muted small"> {t("per_night")}</span></td>
                  <td>{r.available === null ? <span className="muted small">{t("select_dates")}</span> : r.available ? <span className="avail ok">{t("available")}</span> : <span className="avail no">{t("unavailable")}</span>}</td>
                  <td><button className="btn btn-primary" disabled={r.available === false || r.capacity < guests} data-testid={`book-room-${r.id}`}
                    onClick={() => nav(`/book/${r.id}?hotel=${hotel.id}&check_in=${checkIn}&check_out=${checkOut}&guests=${guests}`)}>{t("book")}</button></td>
                </tr>
              ))}
            </tbody></table>
          </section>
          <section className="card"><h2>{t("reviews")} ({hotel.reviews_count})</h2>
            {hotel.reviews.length === 0 && <p className="muted">{t("empty")}</p>}
            {hotel.reviews.map((r) => (
              <div key={r.id} className="review" data-testid="review"><span className="rating">{r.rating}</span><div><strong>{r.author}</strong><p>{r.comment}</p></div></div>
            ))}
          </section>
        </div>
        <aside className="card sticky">
          <h3>{t("house_rules")}</h3>
          <p className="small">{t("check_in")}: <b>{hotel.check_in_time}</b> · {t("check_out")}: <b>{hotel.check_out_time}</b></p>
          <p className="small" data-testid="house-rules">{hotel.house_rules}</p>
          <a href="#rooms" className="btn btn-accent block">{t("book")}</a>
        </aside>
      </div>
    </div>
  );
}
