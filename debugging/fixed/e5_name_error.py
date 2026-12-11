def booking_reference(booking_id: int) -> str:
    prefix = "QH-"
    return prefix + str(booking_id).zfill(6)


if __name__ == "__main__":
    print(booking_reference(42))
