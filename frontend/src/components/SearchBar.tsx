import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { api, isoDate, nightsBetween, type City } from "../lib/api";
import { localized, useI18n } from "../lib/i18n";

export default function SearchBar({ compact = false }: { compact?: boolean }) {
  const { t, lang } = useI18n();
  const nav = useNavigate();
  const [cities, setCities] = useState<City[]>([]);
  const [city, setCity] = useState("");
  const [checkIn, setCheckIn] = useState(isoDate(14));
  const [checkOut, setCheckOut] = useState(isoDate(16));
  const [guests, setGuests] = useState(2);
  const [error, setError] = useState("");
  useEffect(() => { api<City[]>("/api/cities").then(setCities).catch(() => setCities([])); }, []);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    const n = nightsBetween(checkIn, checkOut);
    if (n < 1) return setError(t("dates_invalid"));
    if (n > 30) return setError(t("max_nights"));
    setError("");
    const qs = new URLSearchParams({ check_in: checkIn, check_out: checkOut, guests: String(guests) });
    if (city) qs.set("city", city);
    nav(`/hotels?${qs.toString()}`);
  };
  return (
    <form className={compact ? "search compact" : "search"} onSubmit={submit} data-testid="search-form">
      <label><span>{t("city")}</span>
        <select value={city} onChange={(e) => setCity(e.target.value)} data-testid="search-city">
          <option value="">{t("any_city")}</option>
          {cities.map((c) => <option key={c.slug} value={c.slug}>{localized(c, "name", lang)}</option>)}
        </select>
      </label>
      <label><span>{t("check_in")}</span><input type="date" value={checkIn} min={isoDate(0)} onChange={(e) => setCheckIn(e.target.value)} data-testid="search-checkin" /></label>
      <label><span>{t("check_out")}</span><input type="date" value={checkOut} min={isoDate(1)} onChange={(e) => setCheckOut(e.target.value)} data-testid="search-checkout" /></label>
      <label className="narrow"><span>{t("guests")}</span><input type="number" min={1} max={8} value={guests} onChange={(e) => setGuests(Number(e.target.value))} data-testid="search-guests" /></label>
      <button className="btn btn-accent" type="submit" data-testid="search-submit">{t("search")}</button>
      {error && <p className="form-error" role="alert" data-testid="search-error">{error}</p>}
    </form>
  );
}
