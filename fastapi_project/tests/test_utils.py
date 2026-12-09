import pytest
from utils import calculate_discount

@pytest.mark.parametrize(
    "price, discount, expected",
    [
        (200, 10, 180),
        (500, 20, 400),
        (1000, 50, 500),
        (300, 0, 300)
    ]
)
def test_calculate_discount(price, discount, expected):
    assert calculate_discount(price, discount) == expected
   

@pytest.mark.parametrize(
    "price, discount",
    [
        (200, -10),
        (500, 150),
    ]
)    

def test_calculate_discount_invalid(discount, price):
    with pytest.raises(ValueError):
        calculate_discount(price, discount)   