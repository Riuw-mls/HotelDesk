import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import HotelCardView from "../components/HotelCardView";
import SearchBar from "../components/SearchBar";
import { api, type City, type HotelPage, type RoomType } from "../lib/api";
import { localized, useI18n } from "../lib/i18n";

const BOOL_KEYS = ["breakfast", "wifi", "parking", "pool", "available_only"] as const;

export default function Hotels() {
  const { t, lang } = useI18n();
  const [params, setParams] = useSearchParams();
  const [data, setData] = useState<HotelPage | null>(null);
  const [cities, setCities] = useState<City[]>([]);
  const [types, setTypes] = useState<RoomType[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api<City[]>("/api/cities").then(setCities).catch(() => undefined);
    api<RoomType[]>("/api/room-types").then(setTypes).catch(() => undefined);
  }, []);

  const qs = params.toString();
  useEffect(() => {
    // BUG-007: ignore (and abort) the response of an outdated query, otherwise a slower earlier
    // response could overwrite the list for the current filters/sort.
    let current = true;
    const ctrl = new AbortController();
    setLoading(true);
    api<HotelPage>(`/api/hotels?${qs}`, { signal: ctrl.signal })
      .then((d) => { if (current) { setData(d); setError(""); } })
      .catch((e: Error) => { if (current) setError(e.message === "NETWORK" ? t("error_network") : e.message); })
      .finally(() => { if (current) setLoading(false); });
    return () => { current = false; ctrl.abort(); };
  }, [qs]); // eslint-disable-line react-hooks/exhaustive-deps

  const set = (key: string, value: string | null) => {
    const next = new URLSearchParams(params);
    if (value === null || value === "") next.delete(key); else next.set(key, value);
    next.delete("page");
    setParams(next);
  };
  const toggleStar = (s: number) => {
    const next = new URLSearchParams(params);
    const current = next.getAll("stars");
    next.delete("stars");
    const values = current.includes(String(s)) ? current.filter((v) => v !== String(s)) : [...current, String(s)];
    values.forEach((v) => next.append("stars", v));
    setParams(next);
  };
  const dateQuery = useMemo(() => {
    const ci = params.get("check_in"), co = params.get("check_out");
    return ci && co ? `?check_in=${ci}&check_out=${co}&guests=${params.get("guests") ?? 1}` : "";
  }, [params]);
  const page = Number(params.get("page") ?? 1);
  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1;

  return (
    <div className="container catalog">
      <SearchBar compact />
      <div className="catalog-layout">
        <aside className="filters" data-testid="filters">
          <div className="filters-head"><h3>{t("filters")}</h3><button className="link" onClick={() => setParams(new URLSearchParams())} data-testid="filters-reset">{t("reset")}</button></div>
          <label>{t("city")}
            <select value={params.get("city") ?? ""} onChange={(e) => set("city", e.target.value)} data-testid="filter-city">
              <option value="">{t("any_city")}</option>
              {cities.map((c) => <option key={c.slug} value={c.slug}>{localized(c, "name", lang)}</option>)}
            </select>
          </label>
          <div className="row2">
            <label>{t("price")} {t("min")}<input type="number" min={0} step={1000} value={params.get("min_price") ?? ""} onChange={(e) => set("min_price", e.target.value)} data-testid="filter-min-price" /></label>
            <label>{t("max")}<input type="number" min={0} step={1000} value={params.get("max_price") ?? ""} onChange={(e) => set("max_price", e.target.value)} data-testid="filter-max-price" /></label>
          </div>
          <fieldset><legend>{t("stars")}</legend>
            <div className="star-filter">{[2, 3, 4, 5].map((s) => (
              <button key={s} type="button" className={params.getAll("stars").includes(String(s)) ? "pill active" : "pill"} onClick={() => toggleStar(s)} data-testid={`filter-stars-${s}`}>{s}★</button>
            ))}</div>
          </fieldset>
          <label>{t("rating_min")}
            <select value={params.get("min_rating") ?? ""} onChange={(e) => set("min_rating", e.target.value)} data-testid="filter-rating">
              <option value="">{t("any")}</option>{[7, 8, 8.5, 9].map((r) => <option key={r} value={r}>{r}+</option>)}
            </select>
          </label>
          <label>{t("room_type")}
            <select value={params.get("room_type") ?? ""} onChange={(e) => set("room_type", e.target.value)} data-testid="filter-room-type">
              <option value="">{t("any")}</option>{types.map((rt) => <option key={rt.code} value={rt.code}>{localized(rt, "name", lang)}</option>)}
            </select>
          </label>
          {BOOL_KEYS.map((k) => (
            <label key={k} className="check"><input type="checkbox" checked={params.get(k) === "true"} onChange={(e) => set(k, e.target.checked ? "true" : null)} data-testid={`filter-${k}`} /> {t(k)}</label>
          ))}
        </aside>
        <section>
          <div className="results-head">
            <p data-testid="results-count">{t("found")}: <b>{data?.total ?? 0}</b></p>
            <label className="sort">{t("sort")}
              <select value={params.get("sort") ?? "popularity"} onChange={(e) => set("sort", e.target.value)} data-testid="sort-select">
                <option value="popularity">{t("sort_popularity")}</option>
                <option value="price_asc">{t("sort_price_asc")}</option>
                <option value="price_desc">{t("sort_price_desc")}</option>
                <option value="rating">{t("sort_rating")}</option>
              </select>
            </label>
          </div>
          {error && <p className="alert" role="alert" data-testid="catalog-error">{error}</p>}
          {loading && <p className="muted">{t("loading")}</p>}
          {!loading && data && data.items.length === 0 && <p className="empty" data-testid="no-results">{t("no_results")}</p>}
          <div className="grid">{data?.items.map((h) => <HotelCardView key={h.id} hotel={h} query={dateQuery} />)}</div>
          {pages > 1 && (
            <div className="pager">{Array.from({ length: pages }).map((_, i) => (
              <button key={i} className={page === i + 1 ? "pill active" : "pill"} onClick={() => { const n = new URLSearchParams(params); n.set("page", String(i + 1)); setParams(n); }} data-testid={`page-${i + 1}`}>{i + 1}</button>
            ))}</div>
          )}
        </section>
      </div>
    </div>
  );
}
