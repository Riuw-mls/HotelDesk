# УЧЕБНЫЙ ДЕФЕКТ: TypeError — цена из JSON пришла строкой, умножение Decimal на str.
from decimal import Decimal

payload = {"price_per_night": "25000", "discount": "10"}


def apply_discount(price, percent):
    return price - price * percent / 100


if __name__ == "__main__":
    print(apply_discount(Decimal(payload["price_per_night"]), payload["discount"]))
