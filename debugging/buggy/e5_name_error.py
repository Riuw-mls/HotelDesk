# УЧЕБНЫЙ ДЕФЕКТ: NameError — опечатка в имени переменной.
def booking_reference(booking_id):
    prefix = "QH-"
    return prefx + str(booking_id).zfill(6)


if __name__ == "__main__":
    print(booking_reference(42))
