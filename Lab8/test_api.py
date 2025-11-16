import pytest
import json

from misc import delete_product, add_product, edit_product, check_product_fields, get_products, find_product_by_id


def load_test_data(filename):
    with open(filename) as f:
        return json.load(f)


@pytest.fixture(scope='module')
def valid_test_data():
    return load_test_data("test_data/valid_data.json")


@pytest.fixture(scope='module')
def invalid_test_data():
    return load_test_data("test_data/invalid_data.json")


class TestDeleteProduct:
    def test_delete_product(self, valid_test_data):
        product = valid_test_data["valid_product_min_category_id"]
        added_product = add_product(product)
        assert added_product is not None, f"Failed to add product for deletion with key 'valid_product_min_category_id'"

        product_id = str(added_product['id'])

        status_delete = delete_product(product_id)
        assert status_delete == 1, f"Failed to delete product with id '{product_id}'. Status: {status_delete}"

        products = get_products()
        found_product = find_product_by_id(products, product_id)
        assert found_product is None, f"Product with id '{product_id}' is still present after deletion"


class TestAddValidProduct:
    @staticmethod
    def add_product_helper(valid_test_data, product_keys):
        for product_key in product_keys:
            product = valid_test_data[product_key]
            added_product = add_product(product)

            assert added_product is not None, f"Failed to add product with key '{product_key}'"

            product_id = str(added_product['id'])
            products = get_products()
            found_product = find_product_by_id(products, product_id)

            assert found_product is not None, f"Product with id '{product_id}' not found in product list"

            check_product_fields(product, found_product)
            status_delete = delete_product(product_id)

            assert status_delete == 1, f"Failed to delete product with key '{product_key}'. Status: {status_delete}"

    def test_category_id(self, valid_test_data):
        product_keys = ["valid_product_min_category_id", "valid_product_max_category_id"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_title(self, valid_test_data):
        product_keys = ["valid_product_min_title", "valid_product_max_title"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_content(self, valid_test_data):
        product_keys = ["valid_product_min_content", "valid_product_max_content"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_price(self, valid_test_data):
        product_keys = ["valid_product_min_price", "valid_product_max_price"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_old_price(self, valid_test_data):
        product_keys = ["valid_product_min_old_price", "valid_product_max_old_price"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_status(self, valid_test_data):
        product_keys = ["valid_product_min_status", "valid_product_max_status"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_keywords(self, valid_test_data):
        product_keys = ["valid_product_min_keywords", "valid_product_max_keywords"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_description(self, valid_test_data):
        product_keys = ["valid_product_min_description", "valid_product_max_description"]
        self.add_product_helper(valid_test_data, product_keys)

    def test_hit(self, valid_test_data):
        product_keys = ["valid_product_min_hit", "valid_product_max_hit"]
        self.add_product_helper(valid_test_data, product_keys)


class TestAddInvalidProduct:
    @staticmethod
    def add_product_helper(invalid_test_data, product_keys):
        for product_key in product_keys:
            product = invalid_test_data[product_key]
            added_product = add_product(product)

            assert added_product is None, f"Invalid product with key '{product_key}' was added"

    def test_category_id(self, invalid_test_data):
        product_keys = ["invalid_category_id_empty"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_title(self, invalid_test_data):
        product_keys = ["invalid_title_above_range"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_content(self, invalid_test_data):
        product_keys = ["invalid_content_above_range"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_price(self, invalid_test_data):
        product_keys = ["invalid_price_type", "invalid_price_below_range", "invalid_price_above_range",
                        "invalid_price_empty"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_old_price(self, invalid_test_data):
        product_keys = ["invalid_old_price_type", "invalid_old_price_below_range", "invalid_old_price_above_range",
                        "invalid_old_price_empty"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_keywords(self, invalid_test_data):
        product_keys = ["invalid_keywords_above_range"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_description(self, invalid_test_data):
        product_keys = ["invalid_description_above_range"]
        self.add_product_helper(invalid_test_data, product_keys)

    def test_empty_product(self, invalid_test_data):
        product_keys = ["invalid_empty_product"]
        self.add_product_helper(invalid_test_data, product_keys)


class TestEditProduct:
    def test_valid_edit_title(self, valid_test_data):
        product_key = "valid_product_for_edit"
        product = valid_test_data[product_key]

        added_product = add_product(product)
        assert added_product is not None, f"Failed to add product for editing with key '{product_key}'"

        product_id = str(added_product['id'])

        products = get_products()
        product = find_product_by_id(products, product_id)
        assert product is not None, f"Product with id '{product_id}' not found after adding"

        edited_product = product.copy()
        edited_product['title'] = "Updated Title"
        edited_product_response = edit_product(edited_product)
        assert edited_product_response is not None, "Failed to edit product"

        updated_products = get_products()
        result_product = find_product_by_id(updated_products, product_id)
        assert result_product is not None, f"Product with id '{product_id}' not found after editing"
        check_product_fields(edited_product, result_product)

        status_delete = delete_product(product_id)
        assert status_delete == 1, f"Failed to delete product after editing. Status: {status_delete}"

    def test_edit_invalid_product(self, valid_test_data, invalid_test_data):
        product_key = "valid_product_min_category_id"
        product = valid_test_data[product_key]

        added_product = add_product(product)
        assert added_product is not None, f"Failed to add product for editing with key '{product_key}'"

        product_id = str(added_product['id'])

        products = get_products()
        product = find_product_by_id(products, product_id)
        assert product is not None, f"Product with id '{product_id}' not found after adding"

        invalid_product = invalid_test_data['invalid_category_id_empty']
        invalid_product['id'] = product_id
        edited_product_response = edit_product(invalid_product)
        assert edited_product_response is None, "Invalid product was edited"

        updated_products = get_products()
        result_product = find_product_by_id(updated_products, product_id)
        assert result_product is not None, f"Product with id '{product_id}' not found after invalid edit attempt"
        check_product_fields(product, result_product)

        status_delete = delete_product(product_id)
        assert status_delete == 1, f"Failed to delete product after invalid edit attempt. Status: {status_delete}"


if __name__ == "__main__":
    pytest.main(["-s", __file__])
