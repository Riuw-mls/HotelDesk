import { createContext, useContext, useState, type ReactNode } from "react";

export type Lang = "kk" | "ru" | "en";

const dict = {
  nav_hotels: { kk: "Қонақүйлер", ru: "Отели", en: "Hotels" },
  nav_destinations: { kk: "Бағыттар", ru: "Направления", en: "Destinations" },
  nav_offers: { kk: "Ұсыныстар", ru: "Предложения", en: "Offers" },
  nav_account: { kk: "Жеке кабинет", ru: "Личный кабинет", en: "My account" },
  nav_admin: { kk: "Әкімші", ru: "Админ", en: "Admin" },
  login: { kk: "Кіру", ru: "Войти", en: "Sign in" },
  logout: { kk: "Шығу", ru: "Выйти", en: "Sign out" },
  register: { kk: "Тіркелу", ru: "Регистрация", en: "Sign up" },
  hero_title: { kk: "Қазақстанды жайлы қонақүйлерден ашыңыз", ru: "Откройте Казахстан из уютных отелей", en: "Discover Kazakhstan from beautiful stays" },
  hero_sub: { kk: "Астанадан Бурабайға дейін — 8 қала, 32 қонақүй, ашық бағалар және жедел растау.", ru: "От Астаны до Бурабая — 8 городов, 32 отеля, прозрачные цены и мгновенное подтверждение.", en: "From Astana to Burabay — 8 cities, 32 hotels, transparent prices and instant confirmation." },
  city: { kk: "Қала", ru: "Город", en: "City" },
  any_city: { kk: "Кез келген қала", ru: "Любой город", en: "Any city" },
  check_in: { kk: "Кіру күні", ru: "Заезд", en: "Check-in" },
  check_out: { kk: "Шығу күні", ru: "Выезд", en: "Check-out" },
  guests: { kk: "Қонақтар", ru: "Гости", en: "Guests" },
  search: { kk: "Іздеу", ru: "Найти", en: "Search" },
  popular_destinations: { kk: "Танымал бағыттар", ru: "Популярные направления", en: "Popular destinations" },
  featured_hotels: { kk: "Ұсынылатын қонақүйлер", ru: "Рекомендуемые отели", en: "Featured hotels" },
  special_offers: { kk: "Арнайы ұсыныстар", ru: "Специальные предложения", en: "Special offers" },
  hotels_count: { kk: "қонақүй", ru: "отелей", en: "hotels" },
  from: { kk: "бастап", ru: "от", en: "from" },
  per_night: { kk: "/ түн", ru: "/ ночь", en: "/ night" },
  reviews: { kk: "пікір", ru: "отзывов", en: "reviews" },
  view: { kk: "Көру", ru: "Смотреть", en: "View" },
  filters: { kk: "Сүзгілер", ru: "Фильтры", en: "Filters" },
  price: { kk: "Баға, ₸", ru: "Цена, ₸", en: "Price, ₸" },
  min: { kk: "мин", ru: "мин", en: "min" },
  max: { kk: "макс", ru: "макс", en: "max" },
  stars: { kk: "Жұлдыздар", ru: "Звёзды", en: "Stars" },
  rating_min: { kk: "Рейтинг кемінде", ru: "Рейтинг от", en: "Rating from" },
  room_type: { kk: "Нөмір түрі", ru: "Тип номера", en: "Room type" },
  any: { kk: "Кез келген", ru: "Любой", en: "Any" },
  breakfast: { kk: "Таңғы ас кіреді", ru: "Завтрак включён", en: "Breakfast included" },
  wifi: { kk: "Wi-Fi", ru: "Wi-Fi", en: "Wi-Fi" },
  parking: { kk: "Тұрақ", ru: "Парковка", en: "Parking" },
  pool: { kk: "Бассейн", ru: "Бассейн", en: "Pool" },
  available_only: { kk: "Тек бос нөмірлер", ru: "Только свободные", en: "Available only" },
  sort: { kk: "Сұрыптау", ru: "Сортировка", en: "Sort" },
  sort_popularity: { kk: "Танымалдығы", ru: "Популярность", en: "Popularity" },
  sort_price_asc: { kk: "Арзаннан қымбатқа", ru: "Сначала дешевле", en: "Price: low to high" },
  sort_price_desc: { kk: "Қымбаттан арзанға", ru: "Сначала дороже", en: "Price: high to low" },
  sort_rating: { kk: "Рейтинг", ru: "Рейтинг", en: "Rating" },
  reset: { kk: "Тазалау", ru: "Сбросить", en: "Reset" },
  found: { kk: "Табылды", ru: "Найдено", en: "Found" },
  no_results: { kk: "Сұранысқа сай қонақүй табылмады. Сүзгілерді өзгертіп көріңіз.", ru: "По запросу ничего не найдено. Попробуйте изменить фильтры.", en: "No hotels match your search. Try changing the filters." },
  free_rooms: { kk: "бос нөмір", ru: "свободных номеров", en: "rooms available" },
  amenities: { kk: "Ыңғайлылықтар", ru: "Удобства", en: "Amenities" },
  rooms: { kk: "Нөмірлер", ru: "Номера", en: "Rooms" },
  house_rules: { kk: "Тұру ережелері", ru: "Правила проживания", en: "House rules" },
  about: { kk: "Қонақүй туралы", ru: "Об отеле", en: "About the hotel" },
  capacity: { kk: "Сыйымдылығы", ru: "Вместимость", en: "Capacity" },
  available: { kk: "Бос", ru: "Свободен", en: "Available" },
  unavailable: { kk: "Бос емес", ru: "Занят", en: "Booked" },
  select_dates: { kk: "Бос нөмірлерді көру үшін күндерді таңдаңыз", ru: "Выберите даты, чтобы увидеть доступность", en: "Select dates to see availability" },
  book: { kk: "Брондау", ru: "Забронировать", en: "Book" },
  add_favorite: { kk: "Таңдаулыға", ru: "В избранное", en: "Save" },
  in_favorite: { kk: "Таңдаулыда", ru: "В избранном", en: "Saved" },
  booking_title: { kk: "Брондауды рәсімдеу", ru: "Оформление бронирования", en: "Complete your booking" },
  nights: { kk: "түн", ru: "ночей", en: "nights" },
  base_price: { kk: "Негізгі баға", ru: "Базовая стоимость", en: "Base price" },
  long_stay: { kk: "Ұзақ тұру жеңілдігі", ru: "Скидка за длительное проживание", en: "Long-stay discount" },
  promo_code: { kk: "Промокод", ru: "Промокод", en: "Promo code" },
  apply: { kk: "Қолдану", ru: "Применить", en: "Apply" },
  discount: { kk: "Жеңілдік", ru: "Скидка", en: "Discount" },
  total: { kk: "Барлығы", ru: "Итого", en: "Total" },
  special_requests: { kk: "Арнайы тілектер", ru: "Особые пожелания", en: "Special requests" },
  confirm_booking: { kk: "Брондауды растау", ru: "Подтвердить бронирование", en: "Confirm booking" },
  payment_test: { kk: "Төлем (тест режимі)", ru: "Оплата (тестовый режим)", en: "Payment (test mode)" },
  payment_note: { kk: "Бұл — имитация. Карта деректері сұралмайды, нақты ақша алынбайды.", ru: "Это имитация. Данные карты не запрашиваются, реальные деньги не списываются.", en: "This is a simulation. No card data is requested and no real money is charged." },
  pay_success: { kk: "Сәтті төлемді имитациялау", ru: "Имитировать успешную оплату", en: "Simulate successful payment" },
  pay_decline: { kk: "Қабылданбаған төлем", ru: "Имитировать отказ", en: "Simulate declined payment" },
  booking_confirmed: { kk: "Брондау расталды!", ru: "Бронирование подтверждено!", en: "Booking confirmed!" },
  download_pdf: { kk: "PDF растау", ru: "PDF-подтверждение", en: "PDF confirmation" },
  status_pending: { kk: "Күтуде", ru: "Ожидает оплаты", en: "Pending" },
  status_confirmed: { kk: "Расталды", ru: "Подтверждено", en: "Confirmed" },
  status_checked_in: { kk: "Тұрып жатыр", ru: "Заселён", en: "Checked-in" },
  status_completed: { kk: "Аяқталды", ru: "Завершено", en: "Completed" },
  status_cancelled: { kk: "Болдырылмады", ru: "Отменено", en: "Cancelled" },
  email: { kk: "Email", ru: "Email", en: "Email" },
  password: { kk: "Құпиясөз", ru: "Пароль", en: "Password" },
  full_name: { kk: "Аты-жөні", ru: "ФИО", en: "Full name" },
  phone: { kk: "Телефон", ru: "Телефон", en: "Phone" },
  password_hint: { kk: "Кемінде 8 таңба, бас және кіші әріп, сан", ru: "Минимум 8 символов, заглавная и строчная буквы, цифра", en: "At least 8 characters, upper & lower case letters and a digit" },
  no_account: { kk: "Аккаунтыңыз жоқ па?", ru: "Нет аккаунта?", en: "No account yet?" },
  have_account: { kk: "Аккаунтыңыз бар ма?", ru: "Уже есть аккаунт?", en: "Already have an account?" },
  verify_title: { kk: "Email-ді растаңыз", ru: "Подтвердите email", en: "Verify your email" },
  verify_demo: { kk: "Демо режимде растау сілтемесі осында көрсетіледі (нақты хат жіберілмейді).", ru: "В демо-режиме ссылка подтверждения показывается здесь (реальное письмо не отправляется).", en: "In demo mode the verification link is shown here (no real e-mail is sent)." },
  verify_btn: { kk: "Email-ді растау", ru: "Подтвердить email", en: "Verify email" },
  verified: { kk: "Email расталды", ru: "Email подтверждён", en: "Email verified" },
  not_verified: { kk: "Email расталмаған", ru: "Email не подтверждён", en: "Email not verified" },
  profile: { kk: "Жеке деректер", ru: "Личные данные", en: "Profile" },
  active_bookings: { kk: "Белсенді брондаулар", ru: "Активные бронирования", en: "Active bookings" },
  history: { kk: "Брондау тарихы", ru: "История бронирований", en: "Booking history" },
  favorites: { kk: "Таңдаулы қонақүйлер", ru: "Избранные отели", en: "Favourite hotels" },
  my_reviews: { kk: "Менің пікірлерім", ru: "Мои отзывы", en: "My reviews" },
  cancel_booking: { kk: "Болдырмау", ru: "Отменить", en: "Cancel" },
  change_dates: { kk: "Күнді өзгерту", ru: "Изменить даты", en: "Change dates" },
  save: { kk: "Сақтау", ru: "Сохранить", en: "Save" },
  pay: { kk: "Төлеу", ru: "Оплатить", en: "Pay" },
  leave_review: { kk: "Пікір қалдыру", ru: "Оставить отзыв", en: "Leave a review" },
  empty: { kk: "Әзірге бос", ru: "Пока пусто", en: "Nothing here yet" },
  confirm_cancel: { kk: "Брондауды шынымен болдырмайсыз ба?", ru: "Точно отменить бронирование?", en: "Cancel this booking?" },
  error_network: { kk: "Серверге қосылу мүмкін емес. Кейінірек қайталаңыз.", ru: "Сервер недоступен. Повторите позже.", en: "Server is unreachable. Please try again later." },
  not_found: { kk: "Бет табылмады", ru: "Страница не найдена", en: "Page not found" },
  go_home: { kk: "Басты бетке", ru: "На главную", en: "Go home" },
  demo_notice: { kk: "Барлық қонақүйлер, бағалар және рейтингтер — оқу жобасының демо-деректері.", ru: "Все отели, цены и рейтинги — демонстрационные данные учебного проекта.", en: "All hotels, prices and ratings are demo data of an academic project." },
  why_title: { kk: "Неліктен QonaqHub?", ru: "Почему QonaqHub?", en: "Why QonaqHub?" },
  why_1: { kk: "Ашық баға: салықтар мен жеңілдіктер бірден есептеледі", ru: "Прозрачная цена: скидки считаются сразу", en: "Transparent pricing with instant discounts" },
  why_2: { kk: "Қос брондаудан сервер деңгейінде қорғау", ru: "Защита от двойного бронирования на сервере", en: "Server-side protection from double booking" },
  why_3: { kk: "Үш тілде: қазақша, орысша, ағылшынша", ru: "Три языка: казахский, русский, английский", en: "Three languages: Kazakh, Russian, English" },
  stats: { kk: "Статистика", ru: "Статистика", en: "Statistics" },
  revenue: { kk: "Табыс (демо)", ru: "Доход (демо)", en: "Revenue (demo)" },
  occupancy: { kk: "Толымдылық, 30 күн", ru: "Загрузка, 30 дней", en: "Occupancy, 30 days" },
  users: { kk: "Пайдаланушылар", ru: "Пользователи", en: "Users" },
  bookings: { kk: "Брондаулар", ru: "Бронирования", en: "Bookings" },
  audit: { kk: "Әрекеттер журналы", ru: "Журнал действий", en: "Audit log" },
  hotels: { kk: "Қонақүйлер", ru: "Отели", en: "Hotels" },
  status: { kk: "Мәртебе", ru: "Статус", en: "Status" },
  actions: { kk: "Әрекеттер", ru: "Действия", en: "Actions" },
  delete: { kk: "Жою", ru: "Удалить", en: "Delete" },
  role: { kk: "Рөл", ru: "Роль", en: "Role" },
  block: { kk: "Бұғаттау", ru: "Заблокировать", en: "Block" },
  unblock: { kk: "Бұғаттан шығару", ru: "Разблокировать", en: "Unblock" },
  add_hotel: { kk: "Қонақүй қосу", ru: "Добавить отель", en: "Add hotel" },
  add_room: { kk: "Нөмір қосу", ru: "Добавить номер", en: "Add room" },
  name: { kk: "Атауы", ru: "Название", en: "Name" },
  address: { kk: "Мекенжай", ru: "Адрес", en: "Address" },
  hide: { kk: "Жасыру", ru: "Скрыть", en: "Hide" },
  show: { kk: "Көрсету", ru: "Показать", en: "Show" },
  loading: { kk: "Жүктелуде…", ru: "Загрузка…", en: "Loading…" },
  required: { kk: "Міндетті өріс", ru: "Обязательное поле", en: "Required field" },
  invalid_email: { kk: "Email форматы қате", ru: "Неверный формат email", en: "Invalid email format" },
  dates_invalid: { kk: "Шығу күні кіру күнінен кейін болуы тиіс", ru: "Дата выезда должна быть позже даты заезда", en: "Check-out must be after check-in" },
  max_nights: { kk: "Ең көбі 30 түн", ru: "Максимум 30 ночей", en: "Maximum 30 nights" },
  login_required: { kk: "Брондау үшін жүйеге кіріңіз", ru: "Войдите, чтобы забронировать", en: "Sign in to book" },
} as const;

export type DictKey = keyof typeof dict;

type Ctx = { lang: Lang; setLang: (l: Lang) => void; t: (k: DictKey) => string };
const I18nContext = createContext<Ctx | null>(null);

export function I18nProvider({ children }: { children: ReactNode }) {
  const initial = (localStorage.getItem("qh_lang") as Lang | null) ?? "kk";
  const [lang, setLangState] = useState<Lang>(initial);
  const setLang = (l: Lang) => {
    localStorage.setItem("qh_lang", l);
    document.documentElement.lang = l;
    setLangState(l);
  };
  const t = (k: DictKey) => dict[k][lang];
  return <I18nContext.Provider value={{ lang, setLang, t }}>{children}</I18nContext.Provider>;
}

export function useI18n(): Ctx {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n outside provider");
  return ctx;
}

export function localized<T extends Record<string, unknown>>(obj: T, field: string, lang: Lang): string {
  return String(obj[`${field}_${lang}`] ?? obj[`${field}_en`] ?? "");
}
