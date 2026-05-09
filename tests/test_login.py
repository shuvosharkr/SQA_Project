"""
Login test cases for SauceDemo.

TC01 — Valid login using BROKEN locators  -> self-healing expected
TC02 — Invalid credentials               -> error message asserted
TC03 — Empty fields submission           -> validation error asserted
TC08 — Locked-out user shows error
TC09 — Login page title is 'Swag Labs'
TC10 — Login page URL matches BASE_URL
TC11 — Username and password fields are visible on load
"""

import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from tests.base_test import BaseTest
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD, BROKEN_LOCATORS, ELEMENT_DESCRIPTIONS

logger = logging.getLogger(__name__)


class LoginTest(BaseTest):

    def run_all(self, reporter):
        self.setup(reporter)
        try:
            self.run_test("TC01_Valid_Login_With_Broken_Locators",   self._tc01_valid_login)
            self.run_test("TC02_Invalid_Credentials_Error_Message",  self._tc02_invalid_login)
            self.run_test("TC03_Empty_Fields_Validation_Error",      self._tc03_empty_fields)
            self.run_test("TC08_Locked_Out_User_Error",              self._tc08_locked_out_user)
            self.run_test("TC09_Login_Page_Title",                   self._tc09_page_title)
            self.run_test("TC10_Login_Page_URL",                     self._tc10_page_url)
            self.run_test("TC11_Login_Fields_Visible_On_Load",       self._tc11_fields_visible)
        finally:
            self.teardown()

    # ------------------------------------------------------------------

    def _go_to_login(self):
        self.driver.delete_all_cookies()
        try:
            self.driver.execute_script(
                "window.localStorage.clear(); window.sessionStorage.clear();"
            )
        except Exception:
            pass
        self.driver.get(BASE_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "user-name"))
        )

    def _heal_and_get(self, key: str):
        elem, _, _ = self.healer.find_element(
            BROKEN_LOCATORS[key], key, ELEMENT_DESCRIPTIONS[key]
        )
        if elem is None:
            raise AssertionError(f"Self-healing failed for element '{key}'")
        return elem

    def _wait_for_error(self):
        """Try multiple selectors since SauceDemo's error element structure may vary."""
        time.sleep(0.8)  # Brief pause for React to update DOM
        selectors = [
            "[data-test='error']",
            ".error-message-container h3",
            ".error-message-container",
        ]
        for sel in selectors:
            try:
                elem = WebDriverWait(self.driver, 6).until(
                    EC.visibility_of_element_located((By.CSS_SELECTOR, sel))
                )
                if elem.text.strip():
                    return elem
            except Exception:
                continue
        raise AssertionError(
            f"Error message element not found. URL: {self.driver.current_url}, "
            f"Title: {self.driver.title}"
        )

    # ------------------------------------------------------------------

    def _tc01_valid_login(self):
        """Login with valid credentials through intentionally broken locators."""
        self._go_to_login()

        username_field = self._heal_and_get("username_field")
        password_field = self._heal_and_get("password_field")
        login_button   = self._heal_and_get("login_button")

        username_field.send_keys(VALID_USERNAME)
        password_field.send_keys(VALID_PASSWORD)
        self.driver.execute_script("arguments[0].click();", login_button)

        WebDriverWait(self.driver, 10).until(EC.url_contains("inventory"))
        assert "inventory" in self.driver.current_url, (
            f"Expected inventory page. Got: {self.driver.current_url}"
        )

    def _tc02_invalid_login(self):
        """Wrong credentials should display an error message."""
        self._go_to_login()

        username_field = self._heal_and_get("username_field")
        password_field = self._heal_and_get("password_field")
        login_button   = self._heal_and_get("login_button")

        username_field.send_keys("wrong_user")
        password_field.send_keys("wrong_pass")
        self.driver.execute_script("arguments[0].click();", login_button)

        error = self._wait_for_error()
        assert error.is_displayed(), "Expected an error message but none was visible."

    def _tc03_empty_fields(self):
        """Submitting empty form should show a validation error."""
        self._go_to_login()

        login_button = self._heal_and_get("login_button")
        self.driver.execute_script("arguments[0].click();", login_button)

        error = self._wait_for_error()
        assert "required" in error.text.lower() or "username" in error.text.lower(), (
            f"Unexpected error text: {error.text}"
        )

    def _tc08_locked_out_user(self):
        """Locked-out user should see a specific error message."""
        self._go_to_login()

        username_field = self._heal_and_get("username_field")
        password_field = self._heal_and_get("password_field")
        login_button   = self._heal_and_get("login_button")

        username_field.clear()
        username_field.send_keys("locked_out_user")
        password_field.clear()
        password_field.send_keys(VALID_PASSWORD)
        self.driver.execute_script("arguments[0].click();", login_button)

        error = self._wait_for_error()
        assert "locked out" in error.text.lower(), (
            f"Expected locked-out message, got: {error.text}"
        )

    def _tc09_page_title(self):
        """Login page should have title 'Swag Labs'."""
        self._go_to_login()
        assert self.driver.title == "Swag Labs", (
            f"Expected 'Swag Labs', got '{self.driver.title}'"
        )

    def _tc10_page_url(self):
        """Login page URL should match BASE_URL."""
        self._go_to_login()
        assert self.driver.current_url.rstrip("/") == BASE_URL.rstrip("/"), (
            f"Expected {BASE_URL}, got {self.driver.current_url}"
        )

    def _tc11_fields_visible(self):
        """Username and password fields must be visible on page load."""
        self._go_to_login()
        u = self.driver.find_element(By.ID, "user-name")
        p = self.driver.find_element(By.ID, "password")
        assert u.is_displayed() and p.is_displayed(), (
            "Login fields are not visible on page load."
        )
