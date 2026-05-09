"""
Checkout flow test cases for SauceDemo.

TC22 — Full checkout info form using BROKEN locators -> self-healing expected
TC23 — Missing first name shows validation error
TC24 — Missing last name shows validation error
TC25 — Missing zip code shows validation error
TC26 — Checkout overview shows correct item and price
TC27 — Complete purchase shows order confirmation
"""

import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from tests.base_test import BaseTest
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD, BROKEN_LOCATORS, ELEMENT_DESCRIPTIONS

logger = logging.getLogger(__name__)


class CheckoutTest(BaseTest):

    def run_all(self, reporter, qwen=None):
        tests = [
            ("TC22_Checkout_Info_Form_Broken_Locators",  self._tc22_checkout_info_healed),
            ("TC23_Checkout_Missing_First_Name_Error",   self._tc23_missing_first_name),
            ("TC24_Checkout_Missing_Last_Name_Error",    self._tc24_missing_last_name),
            ("TC25_Checkout_Missing_Zip_Error",          self._tc25_missing_zip),
            ("TC26_Checkout_Overview_Correct_Item",      self._tc26_overview_item),
            ("TC27_Complete_Purchase_Confirmation",      self._tc27_complete_purchase),
        ]
        for name, fn in tests:
            self.setup(reporter, qwen)
            try:
                self.run_test(name, fn)
            finally:
                self.teardown()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _login(self):
        self.driver.get(BASE_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "user-name"))
        )
        self.driver.find_element(By.ID, "user-name").send_keys(VALID_USERNAME)
        self.driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
        self.driver.find_element(By.ID, "login-button").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains("inventory"))

    def _add_backpack_and_go_to_cart(self):
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))
        )
        self.driver.execute_script("arguments[0].click();", btn)
        WebDriverWait(self.driver, 8).until(
            EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack"))
        )
        self.driver.find_element(By.CSS_SELECTOR, ".shopping_cart_link").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("/cart"))

    def _go_to_checkout(self):
        self.driver.find_element(By.ID, "checkout").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-step-one"))

    def _heal_and_get(self, key: str):
        elem, _, _ = self.healer.find_element(
            BROKEN_LOCATORS[key], key, ELEMENT_DESCRIPTIONS[key]
        )
        if elem is None:
            raise AssertionError(f"Self-healing failed for element '{key}'")
        return elem

    def _wait_for_error(self):
        return WebDriverWait(self.driver, 8).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
        )

    # ------------------------------------------------------------------
    # Test cases
    # ------------------------------------------------------------------

    def _tc22_checkout_info_healed(self):
        """Fill checkout info form using broken locators — self-healing expected for all fields."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        first_el    = self._heal_and_get("checkout_first_name")
        last_el     = self._heal_and_get("checkout_last_name")
        zip_el      = self._heal_and_get("checkout_zip")
        continue_el = self._heal_and_get("checkout_continue")

        self._js_set_value(first_el, "Jane")
        self._js_set_value(last_el, "Doe")
        self._js_set_value(zip_el, "90210")
        self.driver.execute_script("arguments[0].click();", continue_el)

        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-step-two"))
        assert "checkout-step-two" in self.driver.current_url, (
            f"Expected overview page, got {self.driver.current_url}"
        )

    def _tc23_missing_first_name(self):
        """Submitting without first name should show a validation error."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        self.driver.find_element(By.ID, "last-name").send_keys("Doe")
        self.driver.find_element(By.ID, "postal-code").send_keys("90210")
        self.driver.find_element(By.ID, "continue").click()

        error = self._wait_for_error()
        assert "first name" in error.text.lower(), (
            f"Expected first name error, got: {error.text}"
        )

    def _tc24_missing_last_name(self):
        """Submitting without last name should show a validation error."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        self.driver.find_element(By.ID, "first-name").send_keys("Jane")
        self.driver.find_element(By.ID, "postal-code").send_keys("90210")
        self.driver.find_element(By.ID, "continue").click()

        error = self._wait_for_error()
        assert "last name" in error.text.lower(), (
            f"Expected last name error, got: {error.text}"
        )

    def _tc25_missing_zip(self):
        """Submitting without zip code should show a validation error."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        self.driver.find_element(By.ID, "first-name").send_keys("Jane")
        self.driver.find_element(By.ID, "last-name").send_keys("Doe")
        self.driver.find_element(By.ID, "continue").click()

        error = self._wait_for_error()
        assert "postal" in error.text.lower() or "zip" in error.text.lower(), (
            f"Expected zip/postal error, got: {error.text}"
        )

    def _tc26_overview_item(self):
        """Checkout overview should display the added item with its price."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        self.driver.find_element(By.ID, "first-name").send_keys("Jane")
        self.driver.find_element(By.ID, "last-name").send_keys("Doe")
        self.driver.find_element(By.ID, "postal-code").send_keys("90210")
        self.driver.find_element(By.ID, "continue").click()

        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-step-two"))
        items = self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
        assert len(items) == 1, f"Expected 1 item in overview, found {len(items)}"

        item_name = self.driver.find_element(By.CSS_SELECTOR, ".inventory_item_name").text
        assert "Backpack" in item_name, f"Expected Backpack in overview, got: {item_name}"

        price = self.driver.find_element(By.CSS_SELECTOR, ".inventory_item_price").text
        assert "$29.99" in price, f"Expected price $29.99, got: {price}"

    def _tc27_complete_purchase(self):
        """Completing the order using broken finish locator should show confirmation page."""
        self._login()
        self._add_backpack_and_go_to_cart()
        self._go_to_checkout()

        self.driver.find_element(By.ID, "first-name").send_keys("Jane")
        self.driver.find_element(By.ID, "last-name").send_keys("Doe")
        self.driver.find_element(By.ID, "postal-code").send_keys("90210")
        self.driver.find_element(By.ID, "continue").click()

        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-step-two"))

        finish_btn = self._heal_and_get("checkout_finish")
        self.driver.execute_script("arguments[0].click();", finish_btn)

        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-complete"))
        header = self.driver.find_element(By.CSS_SELECTOR, ".complete-header").text
        assert "thank you" in header.lower(), (
            f"Expected confirmation message, got: {header}"
        )
