"""
Inventory/Product test cases for SauceDemo.

TC12 — Product listing shows exactly 6 items
TC13 — Sort by Name A to Z
TC14 — Sort by Name Z to A
TC15 — Sort by Price Low to High
TC16 — Sort by Price High to Low
TC17 — Clicking a product opens its detail page
"""

import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from tests.base_test import BaseTest
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD, BROKEN_LOCATORS, ELEMENT_DESCRIPTIONS

logger = logging.getLogger(__name__)


class InventoryTest(BaseTest):

    def run_all(self, reporter, qwen=None):
        tests = [
            ("TC12_Inventory_Page_Shows_Six_Products", self._tc12_six_products),
            ("TC13_Sort_Products_Name_A_To_Z",         self._tc13_sort_a_to_z),
            ("TC14_Sort_Products_Name_Z_To_A",         self._tc14_sort_z_to_a),
            ("TC15_Sort_Products_Price_Low_To_High",   self._tc15_sort_price_low),
            ("TC16_Sort_Products_Price_High_To_Low",   self._tc16_sort_price_high),
            ("TC17_Product_Detail_Page_Navigation",    self._tc17_product_detail),
        ]
        for name, fn in tests:
            self.setup(reporter, qwen)
            try:
                self.run_test(name, fn)
            finally:
                self.teardown()

    def _login(self):
        self.driver.get(BASE_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "user-name"))
        )
        self.driver.find_element(By.ID, "user-name").send_keys(VALID_USERNAME)
        self.driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
        self.driver.find_element(By.ID, "login-button").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains("inventory"))

    def _heal_and_get(self, key: str):
        elem, _, _ = self.healer.find_element(
            BROKEN_LOCATORS[key], key, ELEMENT_DESCRIPTIONS[key]
        )
        if elem is None:
            raise AssertionError(f"Self-healing failed for element '{key}'")
        return elem

    def _get_product_names(self):
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")]

    def _get_product_prices(self):
        return [float(e.text.replace("$", ""))
                for e in self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")]

    def _sort_by(self, value: str):
        sort_dd = self._heal_and_get("sort_dropdown")
        Select(sort_dd).select_by_value(value)

    # ------------------------------------------------------------------

    def _tc12_six_products(self):
        """Inventory page should list exactly 6 products."""
        self._login()
        items = WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".inventory_item"))
        )
        assert len(items) == 6, f"Expected 6 products, found {len(items)}"

    def _tc13_sort_a_to_z(self):
        """Sort A-Z: product names should be in ascending alphabetical order."""
        self._login()
        self._sort_by("az")
        names = self._get_product_names()
        assert names == sorted(names), f"Products not sorted A-Z: {names}"

    def _tc14_sort_z_to_a(self):
        """Sort Z-A: product names should be in descending alphabetical order."""
        self._login()
        self._sort_by("za")
        names = self._get_product_names()
        assert names == sorted(names, reverse=True), f"Products not sorted Z-A: {names}"

    def _tc15_sort_price_low(self):
        """Sort Low-High: product prices should be in ascending order."""
        self._login()
        self._sort_by("lohi")
        prices = self._get_product_prices()
        assert prices == sorted(prices), f"Prices not sorted low-to-high: {prices}"

    def _tc16_sort_price_high(self):
        """Sort High-Low: product prices should be in descending order."""
        self._login()
        self._sort_by("hilo")
        prices = self._get_product_prices()
        assert prices == sorted(prices, reverse=True), f"Prices not sorted high-to-low: {prices}"

    def _tc17_product_detail(self):
        """Clicking a product name navigates to the detail page with matching title."""
        self._login()
        first = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".inventory_item_name"))
        )
        expected_name = first.text
        first.click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("inventory-item"))
        detail_name = self.driver.find_element(By.CSS_SELECTOR, ".inventory_details_name").text
        assert detail_name == expected_name, (
            f"Product name mismatch: expected '{expected_name}', got '{detail_name}'"
        )
