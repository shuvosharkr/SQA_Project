import time
from behave import when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import BASE_URL, VALID_USERNAME, VALID_PASSWORD


def _wait_for_error(driver):
    time.sleep(0.8)
    for sel in ["[data-test='error']", ".error-message-container h3", ".error-message-container"]:
        try:
            elem = WebDriverWait(driver, 6).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, sel))
            )
            if elem.text.strip():
                return elem
        except Exception:
            continue
    raise AssertionError(f"Error message not found. URL: {driver.current_url}")


@when("I log in with valid credentials using broken locators")
def step_login_broken_locators(context):
    username = context.heal("username_field")
    password = context.heal("password_field")
    login_btn = context.heal("login_button")
    username.send_keys(VALID_USERNAME)
    password.send_keys(VALID_PASSWORD)
    context.driver.execute_script("arguments[0].click();", login_btn)
    WebDriverWait(context.driver, 10).until(EC.url_contains("inventory"))


@when('I enter username "{username}" and password "{password}"')
def step_enter_credentials(context, username, password):
    context.heal("username_field").send_keys(username)
    context.heal("password_field").send_keys(password)


@when("I click the login button")
def step_click_login_button(context):
    context.driver.execute_script(
        "arguments[0].click();", context.heal("login_button")
    )


@then("I should be on the inventory page")
def step_assert_inventory_page(context):
    WebDriverWait(context.driver, 10).until(EC.url_contains("inventory"))
    assert "inventory" in context.driver.current_url, (
        f"Expected inventory page, got: {context.driver.current_url}"
    )


@then("I should see an error message")
def step_see_error(context):
    _wait_for_error(context.driver)


@then('I should see an error message containing "{text}"')
def step_see_error_containing(context, text):
    error = _wait_for_error(context.driver)
    assert text.lower() in error.text.lower(), (
        f"Expected error containing '{text}', got: '{error.text}'"
    )


@then('I should see a validation error containing "{text}"')
def step_see_validation_error(context, text):
    error = _wait_for_error(context.driver)
    assert text.lower() in error.text.lower(), (
        f"Expected validation error containing '{text}', got: '{error.text}'"
    )


@then('the page title should be "{title}"')
def step_page_title(context, title):
    assert context.driver.title == title, (
        f"Expected title '{title}', got '{context.driver.title}'"
    )


@then("the page URL should match the base URL")
def step_page_url_matches(context):
    assert context.driver.current_url.rstrip("/") == BASE_URL.rstrip("/"), (
        f"Expected {BASE_URL}, got {context.driver.current_url}"
    )


@then("the username and password fields should be visible")
def step_fields_visible(context):
    u = context.driver.find_element(By.ID, "user-name")
    p = context.driver.find_element(By.ID, "password")
    assert u.is_displayed() and p.is_displayed(), "Login fields are not visible on page load"
