import pytest
from unittest.mock import Mock
from utils import calculate_discount, get_final_price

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
def test_get_final_price():
    fake_service = Mock()
    fake_service.get_discount.return_value = 20

    result = get_final_price(100, fake_service)

    assert result == 80
    fake_service.get_discount.assert_called_once()
