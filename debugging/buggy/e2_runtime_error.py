# УЧЕБНЫЙ ДЕФЕКТ: Runtime Error (ZeroDivisionError) — средний рейтинг отеля без отзывов.
def average_rating(ratings):
    return round(sum(ratings) / len(ratings), 1)


if __name__ == "__main__":
    print(average_rating([9, 8, 10]))
    print(average_rating([]))  # новый отель без отзывов -> ZeroDivisionError
