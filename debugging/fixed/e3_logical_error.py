from datetime import date
from decimal import Decimal


def calculate_nights(check_in: date, check_out: date) -> int:
    return (check_out - check_in).days


def total_price(price_per_night: str, check_in: date, check_out: date) -> Decimal:
    return Decimal(price_per_night) * calculate_nights(check_in, check_out)


if __name__ == "__main__":
    print(total_price("25000", date(2027, 3, 10), date(2027, 3, 12)))
