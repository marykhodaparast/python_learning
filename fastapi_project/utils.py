def calculate_discount(price, discount):
    if discount < 0 or discount > 100:
        raise ValueError("Invalid discount")

    return price - (price * discount / 100)


def get_final_price(price, discount_service):
    discount = discount_service.get_discount()
    return calculate_discount(price, discount)

def get_product_price(product_service, product_id):
    return product_service.get_price(product_id)