def average_rating(ratings: list[int]) -> float:
    """Return 0.0 for a hotel without reviews instead of crashing."""
    if not ratings:
        return 0.0
    return round(sum(ratings) / len(ratings), 1)


if __name__ == "__main__":
    print(average_rating([9, 8, 10]))
    print(average_rating([]))
