from datetime import date


def calculate_nights(check_in: date, check_out: date) -> int:
    return (check_out - check_in).days
