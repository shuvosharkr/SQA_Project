import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from behave import given
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD


@given("I am on the login page")
def step_on_login_page(context):
    context.driver.delete_all_cookies()
    try:
        context.driver.execute_script(
            "window.localStorage.clear(); window.sessionStorage.clear();"
        )
    except Exception:
        pass
    context.driver.get(BASE_URL)
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.ID, "user-name"))
    )


@given("I am logged in")
def step_logged_in(context):
    context.driver.get(BASE_URL)
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.ID, "user-name"))
    )
    context.driver.find_element(By.ID, "user-name").send_keys(VALID_USERNAME)
    context.driver.find_element(By.ID, "password").send_keys(VALID_PASSWORD)
    context.driver.find_element(By.ID, "login-button").click()
    WebDriverWait(context.driver, 10).until(EC.url_contains("inventory"))


@given("I have added the backpack to the cart")
def step_add_backpack(context):
    btn = WebDriverWait(context.driver, 10).until(
        EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))
    )
    context.driver.execute_script("arguments[0].click();", btn)
    WebDriverWait(context.driver, 8).until(
        EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack"))
    )


@given("I am on the cart page")
def step_navigate_to_cart(context):
    context.driver.find_element(By.CSS_SELECTOR, ".shopping_cart_link").click()
    WebDriverWait(context.driver, 8).until(EC.url_contains("/cart"))


@given("I proceed to checkout")
def step_proceed_to_checkout(context):
    btn = WebDriverWait(context.driver, 12).until(
        EC.element_to_be_clickable((By.ID, "checkout"))
    )
    btn.click()
    # Wait for form field to be interactive, not just URL change
    WebDriverWait(context.driver, 12).until(
        EC.element_to_be_clickable((By.ID, "first-name"))
    )
