"""
Shopping cart test cases for SauceDemo.

TC04 — Add product using BROKEN locator        -> self-healing expected
TC05 — Navigate to cart using BROKEN locator   -> self-healing expected
TC06 — Remove item from cart                   -> cart empty asserted
TC07 — Cart badge count with multiple items    -> badge count asserted
TC18 — Cart persists after page refresh
TC19 — Continue Shopping returns to inventory
TC20 — Checkout button with BROKEN locator     -> self-healing expected
TC21 — Empty cart shows no badge

Each test gets its own fresh browser session to avoid React session state
leaking between tests.
"""

import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from tests.base_test import BaseTest
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD, BROKEN_LOCATORS, ELEMENT_DESCRIPTIONS

logger = logging.getLogger(__name__)


class CartTest(BaseTest):

    def run_all(self, reporter, qwen=None):
        """Run each cart test in its own fresh browser session."""
        tests = [
            ("TC04_Add_To_Cart_With_Broken_Locator",   self._tc04_add_to_cart),
            ("TC05_Navigate_Cart_With_Broken_Locator", self._tc05_navigate_cart),
            ("TC06_Remove_Item_From_Cart",             self._tc06_remove_item),
            ("TC07_Cart_Badge_Count_Multiple_Items",   self._tc07_badge_count),
            ("TC18_Cart_Persists_After_Refresh",       self._tc18_cart_persists),
            ("TC19_Continue_Shopping_Returns_To_Inventory", self._tc19_continue_shopping),
            ("TC20_Checkout_Button_Broken_Locator",    self._tc20_checkout_broken_locator),
            ("TC21_Empty_Cart_No_Badge",               self._tc21_empty_cart_no_badge),
        ]
        for name, fn in tests:
            self.setup(reporter, qwen)
            try:
                self.run_test(name, fn)
            finally:
                self.teardown()

    # ------------------------------------------------------------------

    def _login(self):
        """Navigate to SauceDemo and log in with the standard test user."""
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

    def _add_backpack(self):
        """Add Sauce Labs Backpack using the correct locator and confirm success."""
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))
        )
        self.driver.execute_script("arguments[0].click();", btn)
        WebDriverWait(self.driver, 8).until(
            EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack"))
        )

    # ------------------------------------------------------------------

    def _tc04_add_to_cart(self):
        """Add Sauce Labs Backpack using a broken Add-to-Cart locator."""
        self._login()

        add_btn = self._heal_and_get("add_to_cart_backpack")
        self.driver.execute_script("arguments[0].click();", add_btn)

        # Wait for "Remove" button — definitive confirmation that add succeeded
        remove_btn = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack"))
        )
        assert remove_btn is not None, "Add to cart failed — Remove button did not appear."

        badges = self.driver.find_elements(By.CSS_SELECTOR, ".shopping_cart_badge")
        assert len(badges) > 0 and badges[0].text == "1", (
            f"Expected badge '1', found: {badges[0].text if badges else 'no badge'}"
        )

    def _tc05_navigate_cart(self):
        """Add item then navigate to cart page using a broken cart-link locator."""
        self._login()
        self._add_backpack()

        cart_link = self._heal_and_get("cart_link")
        self.driver.execute_script("arguments[0].click();", cart_link)

        WebDriverWait(self.driver, 8).until(EC.url_contains("/cart"))
        assert "/cart" in self.driver.current_url, (
            f"Expected cart page. Got: {self.driver.current_url}"
        )
        items = self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
        assert len(items) == 1, f"Expected 1 item in cart, found {len(items)}"

    def _tc06_remove_item(self):
        """Add an item, navigate to cart, remove it, verify cart is empty."""
        self._login()
        self._add_backpack()

        self.driver.find_element(By.CSS_SELECTOR, ".shopping_cart_link").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("/cart"))

        remove_btn = WebDriverWait(self.driver, 5).until(
            EC.element_to_be_clickable((By.ID, "remove-sauce-labs-backpack"))
        )
        remove_btn.click()

        # Wait for the cart item to disappear from the DOM
        WebDriverWait(self.driver, 8).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".cart_item")) == 0
        )
        items = self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
        assert len(items) == 0, f"Expected empty cart, found {len(items)} item(s)"

    def _tc18_cart_persists(self):
        """Items added to cart should persist after a page refresh."""
        self._login()
        self._add_backpack()
        self.driver.refresh()
        WebDriverWait(self.driver, 10).until(EC.url_contains("inventory"))
        badge = WebDriverWait(self.driver, 8).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".shopping_cart_badge"))
        )
        assert badge.text == "1", f"Expected badge '1' after refresh, got '{badge.text}'"

    def _tc19_continue_shopping(self):
        """Continue Shopping in cart should return to the inventory page."""
        self._login()
        self._add_backpack()
        self.driver.find_element(By.CSS_SELECTOR, ".shopping_cart_link").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("/cart"))
        self.driver.find_element(By.ID, "continue-shopping").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("inventory"))
        assert "inventory" in self.driver.current_url, (
            f"Expected inventory page, got {self.driver.current_url}"
        )

    def _tc20_checkout_broken_locator(self):
        """Checkout button in cart uses broken locator — self-healing expected."""
        self._login()
        self._add_backpack()
        self.driver.find_element(By.CSS_SELECTOR, ".shopping_cart_link").click()
        WebDriverWait(self.driver, 8).until(EC.url_contains("/cart"))
        checkout_btn = self._heal_and_get("checkout_button")
        self.driver.execute_script("arguments[0].click();", checkout_btn)
        WebDriverWait(self.driver, 8).until(EC.url_contains("checkout-step-one"))
        assert "checkout-step-one" in self.driver.current_url, (
            f"Expected checkout info page, got {self.driver.current_url}"
        )

    def _tc21_empty_cart_no_badge(self):
        """Freshly logged-in session should have no cart badge."""
        self._login()
        badges = self.driver.find_elements(By.CSS_SELECTOR, ".shopping_cart_badge")
        assert len(badges) == 0, f"Expected no badge on empty cart, found {len(badges)}"

    def _tc07_badge_count(self):
        """Add two products and verify the cart badge shows '2'."""
        self._login()

        # Use btn_primary selector: "Add to cart" buttons only.
        # "Remove" buttons share btn_inventory but use btn_secondary, so they
        # are excluded — preventing accidental removal after first add.
        add_btns = WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "button.btn_primary.btn_inventory")
            )
        )
        assert len(add_btns) >= 2, f"Need >= 2 add-to-cart buttons, found {len(add_btns)}."

        self.driver.execute_script("arguments[0].click();", add_btns[0])
        time.sleep(0.5)

        add_btns = self.driver.find_elements(
            By.CSS_SELECTOR, "button.btn_primary.btn_inventory"
        )
        assert len(add_btns) >= 1, "Expected more add-to-cart buttons after first add."
        self.driver.execute_script("arguments[0].click();", add_btns[0])

        badge = WebDriverWait(self.driver, 8).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".shopping_cart_badge"))
        )
        assert badge.text == "2", f"Expected cart badge '2', got '{badge.text}'"
