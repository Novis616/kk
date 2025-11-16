import json

import requests
from const import ADD_PRODUCT_URL, EDIT_PRODUCT_URL, DELETE_PRODUCT_URL, GET_PRODUCTS_URL


def check_product_fields(expected_product, actual_product):
    assert str(expected_product["category_id"]) == str(actual_product["category_id"]), "Category ID mismatch"
    assert str(expected_product["title"]) == str(actual_product["title"]), "Title mismatch"
    assert str(expected_product["content"]) == str(actual_product["content"]), "Content mismatch"
    assert str(expected_product["status"]) == str(actual_product["status"]), "Status mismatch"
    assert str(expected_product["keywords"]) == str(actual_product["keywords"]), "Keywords mismatch"
    assert str(expected_product["description"]) == str(actual_product["description"]), "Description mismatch"
    assert str(expected_product["hit"]) == str(actual_product["hit"]), "Hit mismatch"


def find_product_by_id(products, product_id):
    for product in products:
        if product['id'] == product_id:
            return product
    return None


def get_products():
    response = requests.get(GET_PRODUCTS_URL)
    products = response.json()
    return products


def add_product(product):
    response = requests.post(ADD_PRODUCT_URL, json=product)
    try:
        return response.json()
    except json.decoder.JSONDecodeError:
        return None


def edit_product(product):
    response = requests.post(EDIT_PRODUCT_URL, json=product)
    try:
        return response.json()
    except json.decoder.JSONDecodeError:
        return None


def delete_product(product_id):
    # 0 - не удалилось
    # 1 - удалилось
    response_delete_product = requests.get(f"{DELETE_PRODUCT_URL}?id={product_id}")
    response_delete_product_text = json.loads(response_delete_product.text)
    status = response_delete_product_text["status"]

    return status
