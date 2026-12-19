import pytest

from legacy.pricing import calculate_order_total


def test_empty_order():
    assert calculate_order_total([], "regular", "", "local") == 0


def test_zero_quantity():
    items = [{"quantity": 0, "price": 100}]
    assert calculate_order_total(items, "regular", "", "local") == 0


def test_negative_price():
    items = [{"quantity": 1, "price": -100}]
    assert calculate_order_total(items, "regular", "", "local") == 0


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [(1, 10), (9, 90), (10, 95)],
)
def test_quantity_discount(quantity, expected):
    items = [{"quantity": quantity, "price": 10}]
    assert calculate_order_total(items, "regular", "", "local") == expected


@pytest.mark.parametrize(
    ("customer", "amount", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 1000, 950),
        ("regular", 1001, 900.9),
        ("vip", 1000, 900),
        ("vip", 1001, 850.85),
        ("staff", 500, 500),
        ("staff", 1000, 850),
        ("staff", 1001, 800.8),
        ("unknown", 1200, 1200),
    ],
)
def test_customer_discount(customer, amount, expected):
    items = [{"quantity": 1, "price": amount}]
    assert calculate_order_total(items, customer, "", "local") == expected


@pytest.mark.parametrize(
    ("amount", "promo", "expected"),
    [(100, "WELCOME", 95), (300, "SPRING", 300), (301, "SPRING", 251)],
)
def test_promo(amount, promo, expected):
    items = [{"quantity": 1, "price": amount}]
    assert calculate_order_total(items, "regular", promo, "local") == expected


@pytest.mark.parametrize(
    ("region", "amount", "expected"),
    [
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 800, 950),
        ("international", 801, 901),
    ],
)
def test_delivery_threshold(region, amount, expected):
    items = [{"quantity": 1, "price": amount}]
    assert calculate_order_total(items, "unknown", "", region) == expected
