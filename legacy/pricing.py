"""Розрахунок вартості замовлення."""

BULK_ORDER_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

LARGE_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500

REGULAR_LARGE_ORDER_RATE = 0.10
REGULAR_MEDIUM_ORDER_RATE = 0.05
VIP_LARGE_ORDER_RATE = 0.15
VIP_MEDIUM_ORDER_RATE = 0.10
STAFF_LARGE_ORDER_RATE = 0.20
STAFF_MEDIUM_ORDER_RATE = 0.15

CUSTOMER_DISCOUNTS = {
    "regular": (
        (LARGE_ORDER_THRESHOLD, REGULAR_LARGE_ORDER_RATE),
        (MEDIUM_ORDER_THRESHOLD, REGULAR_MEDIUM_ORDER_RATE),
    ),
    "vip": (
        (LARGE_ORDER_THRESHOLD, VIP_LARGE_ORDER_RATE),
        (MEDIUM_ORDER_THRESHOLD, VIP_MEDIUM_ORDER_RATE),
    ),
    "staff": (
        (LARGE_ORDER_THRESHOLD, STAFF_LARGE_ORDER_RATE),
        (MEDIUM_ORDER_THRESHOLD, STAFF_MEDIUM_ORDER_RATE),
    ),
}

WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_MINIMUM_TOTAL = 300
SPRING_PROMO_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_FREE_DELIVERY_FEE = 100
INTERNATIONAL_DELIVERY_FEE = 150

CURRENCY_DECIMAL_PLACES = 2


def _apply_customer_discount(total, customer_type):
    for threshold, discount_rate in CUSTOMER_DISCOUNTS.get(customer_type, ()):
        if total > threshold:
            return total - total * discount_rate
    return total


def _get_delivery_fee(total, region):
    if region == "local":
        return 0

    if region == "national":
        if total > FREE_DELIVERY_THRESHOLD:
            return 0
        return NATIONAL_DELIVERY_FEE

    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_FREE_DELIVERY_FEE
    return INTERNATIONAL_DELIVERY_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0

    for item in items:
        quantity = item["quantity"]
        price = item["price"]

        if quantity <= 0 or price <= 0:
            continue

        line_total = price * quantity
        if quantity >= BULK_ORDER_MIN_QUANTITY:
            line_total = line_total - line_total * BULK_DISCOUNT_RATE
        total = total + line_total

    total = _apply_customer_discount(total, customer_type)

    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT_RATE

    if promo_code == "SPRING" and total > SPRING_PROMO_MINIMUM_TOTAL:
        total = total - SPRING_PROMO_DISCOUNT

    total = total + _get_delivery_fee(total, region)

    if total < 0:
        total = 0

    return round(total, CURRENCY_DECIMAL_PLACES)
