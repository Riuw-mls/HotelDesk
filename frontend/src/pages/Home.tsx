import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import HotelArt from "../components/HotelArt";
import HotelCardView from "../components/HotelCardView";
import SearchBar from "../components/SearchBar";
import { api, formatKZT, type City, type HotelCard, type Offer } from "../lib/api";
import { localized, useI18n } from "../lib/i18n";

const CITY_ART: Record<string, string> = { astana: "skyline", almaty: "mountain", shymkent: "garden", aktau: "sea", turkestan: "heritage", karaganda: "city", kokshetau: "lake", burabay: "forest" };

export default function Home() {
  const { t, lang } = useI18n();
  const [cities, setCities] = useState<City[]>([]);
  const [featured, setFeatured] = useState<HotelCard[]>([]);
  const [offers, setOffers] = useState<Offer[]>([]);
  const [error, setError] = useState(false);
  useEffect(() => {
    Promise.all([api<City[]>("/api/cities"), api<HotelCard[]>("/api/hotels/featured"), api<Offer[]>("/api/offers")])
      .then(([c, f, o]) => { setCities(c); setFeatured(f); setOffers(o); })
      .catch(() => setError(true));
  }, []);
  return (
    <>
      <section className="hero">
        <div className="hero-art" aria-hidden><HotelArt style="mountain" seed={3} /></div>
        <div className="container hero-inner">
          <p className="eyebrow">Qazaqstan · Kazakhstan · Казахстан</p>
          <h1 data-testid="hero-title">{t("hero_title")}</h1>
          <p className="lead">{t("hero_sub")}</p>
          <SearchBar />
        </div>
      </section>
      {error && <div className="container"><p className="alert" role="alert" data-testid="network-error">{t("error_network")}</p></div>}
      <section className="container section" id="destinations">
        <h2>{t("popular_destinations")}</h2>
        <div className="dest-grid">
          {cities.map((c) => (
            <Link key={c.slug} to={`/hotels?city=${c.slug}`} className="dest" data-testid="destination">
              <HotelArt style={CITY_ART[c.slug] ?? "city"} seed={c.id * 11} />
              <div className="dest-label"><strong>{localized(c, "name", lang)}</strong><span>{c.hotels_count} {t("hotels_count")} · {t("from")} {formatKZT(c.min_price)}</span></div>
            </Link>
          ))}
        </div>
      </section>
      <section className="container section">
        <div className="section-head"><h2>{t("featured_hotels")}</h2><Link to="/hotels" className="link">{t("nav_hotels")} →</Link></div>
        <div className="grid">{featured.map((h) => <HotelCardView key={h.id} hotel={h} />)}</div>
      </section>
      <section className="section offers-band" id="offers">
        <div className="container">
          <h2>{t("special_offers")}</h2>
          <div className="offers">
            {offers.map((o) => (
              <div key={o.code} className="offer" data-testid="offer">
                <span className="offer-pct">−{o.discount_percent}%</span>
                <p>{localized(o, "title", lang)}</p>
                <code>{o.code}</code>
              </div>
            ))}
          </div>
        </div>
      </section>
      <section className="container section why">
        <h2>{t("why_title")}</h2>
        <div className="why-grid">
          {(["why_1", "why_2", "why_3"] as const).map((k, i) => <div key={k} className="why-item"><span className="why-num">0{i + 1}</span><p>{t(k)}</p></div>)}
        </div>
      </section>
    </>
  );
}
