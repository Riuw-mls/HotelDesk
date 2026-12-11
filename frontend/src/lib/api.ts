// Typed REST client for the QonaqHub API.
export const API_URL: string = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type City = {
  id: number; slug: string; name_kk: string; name_ru: string; name_en: string;
  region: string; is_popular: boolean; hotels_count: number; min_price: string | null;
};
export type Amenity = { id: number; code: string; name_kk: string; name_ru: string; name_en: string };
export type RoomType = Amenity;
export type Room = {
  id: number; number: string; capacity: number; price_per_night: string; size_m2: number;
  bed: string; room_type: RoomType; available: boolean | null;
};
export type HotelCard = {
  id: number; name: string; slug: string; stars: number; rating: string; reviews_count: number;
  popularity: number; address: string; city: City; breakfast_included: boolean; art_style: string;
  is_featured: boolean; min_price: string | null; available_rooms: number | null; amenities: Amenity[];
  description_kk: string; description_ru: string; description_en: string;
};
export type Review = { id: number; hotel_id: number; rating: number; comment: string; created_at: string; author: string };
export type HotelDetail = HotelCard & {
  house_rules: string; check_in_time: string; check_out_time: string; rooms: Room[]; reviews: Review[];
};
export type HotelPage = { items: HotelCard[]; total: number; page: number; page_size: number };
export type Offer = {
  code: string; discount_percent: number; min_nights: number; valid_to: string;
  title_kk: string; title_ru: string; title_en: string;
};
export type User = {
  id: number; email: string; full_name: string; phone: string | null; role: "user" | "admin";
  email_verified: boolean; is_active: boolean; preferred_language: string; created_at: string;
};
export type Quote = {
  nights: number; price_per_night: string; base_amount: string; long_stay_percent: number;
  promo_percent: number; discount_percent: number; discount_amount: string; total_amount: string; available: boolean;
};
export type Booking = {
  id: number; reference: string; user_id: number; hotel_id: number; room_id: number; hotel_name: string;
  city_name: string; room_number: string; room_type: string; check_in: string; check_out: string;
  guests: number; nights: number; base_amount: string; discount_percent: number; discount_amount: string;
  total_amount: string; status: BookingStatus; special_requests: string; created_at: string; updated_at: string;
};
export type BookingStatus = "pending" | "confirmed" | "checked_in" | "completed" | "cancelled";
export type AuditLog = {
  id: number; user_id: number | null; action: string; entity: string; entity_id: string;
  details: Record<string, unknown>; ip_address: string; created_at: string;
};

export class ApiError extends Error {
  status: number;
  code?: string;
  constructor(status: number, message: string, code?: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

const TOKEN_KEY = "qh_token";
export const tokenStore = {
  get: (): string | null => localStorage.getItem(TOKEN_KEY),
  set: (t: string) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

function detailToMessage(detail: unknown): { message: string; code?: string } {
  if (typeof detail === "string") return { message: detail };
  if (Array.isArray(detail)) {
    return { message: detail.map((d: { msg?: string }) => d.msg ?? "Validation error").join("; "), code: "VALIDATION" };
  }
  if (detail && typeof detail === "object") {
    const d = detail as { message?: string; code?: string };
    return { message: d.message ?? "Error", code: d.code };
  }
  return { message: "Unexpected error" };
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, { ...init, headers });
  } catch {
    throw new ApiError(0, "NETWORK");
  }
  if (res.status === 204) return undefined as T;
  if (!res.ok) {
    let body: { detail?: unknown } = {};
    try { body = await res.json(); } catch { /* non-JSON error */ }
    const { message, code } = detailToMessage(body.detail);
    if (res.status === 401 && token) tokenStore.clear();
    throw new ApiError(res.status, message, code);
  }
  const type = res.headers.get("content-type") ?? "";
  return (type.includes("application/json") ? res.json() : res.blob()) as Promise<T>;
}

export const post = <T,>(path: string, body?: unknown) =>
  api<T>(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) });
export const put = <T,>(path: string, body: unknown) => api<T>(path, { method: "PUT", body: JSON.stringify(body) });
export const patch = <T,>(path: string, body: unknown) => api<T>(path, { method: "PATCH", body: JSON.stringify(body) });
export const del = <T,>(path: string) => api<T>(path, { method: "DELETE" });

export function formatKZT(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 }).format(Number(value)) + " ₸";
}

export function isoDate(offsetDays: number, from = new Date()): string {
  const d = new Date(from);
  d.setDate(d.getDate() + offsetDays);
  const tz = d.getTimezoneOffset() * 60000;
  return new Date(d.getTime() - tz).toISOString().slice(0, 10);
}

export function nightsBetween(checkIn: string, checkOut: string): number {
  return Math.round((Date.parse(checkOut) - Date.parse(checkIn)) / 86400000);
}
