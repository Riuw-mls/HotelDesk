# QonaqHub — журнал реальных дефектов, найденных при разработке и тестировании

Здесь фиксируются только **реальные** дефекты, обнаруженные в коде QonaqHub.
Учебные (специально внесённые) дефекты описаны отдельно в `debugging/` и `tests/regression/`.

| ID | Дата | Где найден | Описание | Причина | Исправление | Статус |
|----|------|-----------|----------|---------|-------------|--------|
| BUG-001 | 2026-12-10 | Smoke-тест API (curl) | `POST /api/bookings` → 500 Internal Server Error | `SELECT ... FOR UPDATE` применялся к запросу с `LEFT OUTER JOIN room_types` (lazy="joined"); PostgreSQL: *FOR UPDATE cannot be applied to the nullable side of an outer join* | `with_for_update(of=Room)` — блокируется только строка номера | Fixed, retested |
| BUG-002 | 2026-12-10 | Smoke-тест API (curl) | `POST /api/auth/login` → 500 | `UserOut.model_validate(user)` пытался положить ORM-объект `Role` в строковое поле `role` | Явное построение `UserOut` с `role=user.role.name` | Fixed, retested |
| TS-001 | 2026-12-11 | JMeter smoke run (2 users, 8 s) | 35 % ошибок `URISyntaxException` в сэмплере `search` | В JMX использована функция `__chooseRandom`, которой нет в базовом JMeter (это функция плагина) | Заменено на `${__groovy([...][new Random().nextInt(8)])}`; повторный прогон — 0 % ошибок | Fixed, retested (дефект тестового скрипта, не приложения) |
