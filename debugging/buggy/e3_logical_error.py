# УЧЕБНЫЙ ДЕФЕКТ: Logical Error — день выезда ошибочно считается ночью (off-by-one).
# Программа НЕ падает, но клиенту выставляется лишняя ночь.
from datetime import date
from decimal import Decimal


def calculate_nights(check_in, check_out):
    nights = (check_out - check_in).days + 1  # BUG: +1
    return nights


def total_price(price_per_night, check_in, check_out):
    nights = calculate_nights(check_in, check_out)
    return Decimal(price_per_night) * nights


if __name__ == "__main__":
    print(total_price("25000", date(2027, 3, 10), date(2027, 3, 12)))  # ожидаем 50000, получаем 75000
