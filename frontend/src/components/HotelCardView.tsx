import { Link } from "react-router-dom";
import type { HotelCard } from "../lib/api";
import { formatKZT } from "../lib/api";
import { localized, useI18n } from "../lib/i18n";
import HotelArt from "./HotelArt";
import Stars from "./Stars";

export default function HotelCardView({ hotel, query = "" }: { hotel: HotelCard; query?: string }) {
  const { t, lang } = useI18n();
  return (
    <article className="hotel-card" data-testid="hotel-card">
      <Link to={`/hotels/${hotel.id}${query}`} className="hotel-card-media" aria-label={hotel.name}>
        <HotelArt style={hotel.art_style} seed={hotel.id} label={hotel.name} />
        {hotel.breakfast_included && <span className="badge badge-light">☕ {t("breakfast")}</span>}
      </Link>
      <div className="hotel-card-body">
        <div className="hotel-card-top">
          <Stars n={hotel.stars} />
          <span className="rating" data-testid="hotel-rating">{Number(hotel.rating).toFixed(1)}</span>
        </div>
        <h3 data-testid="hotel-name"><Link to={`/hotels/${hotel.id}${query}`}>{hotel.name}</Link></h3>
        <p className="muted">{localized(hotel.city, "name", lang)} · {hotel.reviews_count} {t("reviews")}</p>
        <div className="chips">{hotel.amenities.slice(0, 4).map((a) => <span key={a.code} className="chip">{localized(a, "name", lang)}</span>)}</div>
        <div className="hotel-card-bottom">
          <div>
            <span className="muted small">{t("from")} </span>
            <strong className="price" data-testid="hotel-price" data-price={hotel.min_price ?? ""}>{formatKZT(hotel.min_price)}</strong>
            <span className="muted small"> {t("per_night")}</span>
          </div>
          {hotel.available_rooms !== null && (
            <span className={hotel.available_rooms > 0 ? "avail ok" : "avail no"}>{hotel.available_rooms} {t("free_rooms")}</span>
          )}
        </div>
      </div>
    </article>
  );
}
