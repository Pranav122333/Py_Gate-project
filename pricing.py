DISCOUNT_THRESHOLD = 500
DISCOUNT_RATE = 0.10


def line_total(unit_price, quantity):
    """Price for one order line, with discount if over the threshold."""
    if quantity <= 0:
        raise ValueError("quantity must be greater than 0")
    if unit_price < 0:
        raise ValueError("price cannot be negative")

    subtotal = unit_price * quantity
    if subtotal > DISCOUNT_THRESHOLD:
        subtotal = subtotal * (1 - DISCOUNT_RATE)
    return round(subtotal, 2)


if __name__ == "__main__":
    print(line_total(450, 1))   # 450.0   no discount
    print(line_total(250, 2))   # 500.0   exactly 500, no discount
    print(line_total(250, 3))   # 675.0   750 minus 10%
    print(line_total(450, 2))   # 810.0   900 minus 10%