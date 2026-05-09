from behave import when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def _react_set(driver, field_id, value):
    """Set a React controlled input via the native setter so onChange fires."""
    driver.execute_script("""
        var el = document.getElementById(arguments[0]);
        var setter = Object.getOwnPropertyDescriptor(
            window.HTMLInputElement.prototype, 'value').set;
        setter.call(el, arguments[1]);
        el.dispatchEvent(new Event('input', {bubbles: true}));
        el.dispatchEvent(new Event('change', {bubbles: true}));
    """, field_id, value)


@when('I fill the checkout form using broken locators with first name "{first}" last name "{last}" zip "{zip_code}"')
def step_fill_checkout_broken(context, first, last, zip_code):
    context.heal("checkout_first_name")
    _react_set(context.driver, "first-name", first)

    context.heal("checkout_last_name")
    _react_set(context.driver, "last-name", last)

    context.heal("checkout_zip")
    _react_set(context.driver, "postal-code", zip_code)

    cont = context.heal("checkout_continue")
    context.driver.execute_script("arguments[0].click();", cont)
    WebDriverWait(context.driver, 12).until(EC.url_contains("checkout-step-two"))


@when('I fill the checkout form with first name "{first}" last name "{last}" zip "{zip_code}"')
def step_fill_checkout(context, first, last, zip_code):
    _react_set(context.driver, "first-name", first)
    _react_set(context.driver, "last-name", last)
    _react_set(context.driver, "postal-code", zip_code)


@when('I submit the checkout form with last name "{last}" and zip "{zip_code}"')
def step_submit_missing_first(context, last, zip_code):
    _react_set(context.driver, "last-name", last)
    _react_set(context.driver, "postal-code", zip_code)


@when('I submit the checkout form with first name "{first}" and zip "{zip_code}"')
def step_submit_missing_last(context, first, zip_code):
    _react_set(context.driver, "first-name", first)
    _react_set(context.driver, "postal-code", zip_code)


@when('I submit the checkout form with first name "{first}" and last name "{last}"')
def step_submit_missing_zip(context, first, last):
    _react_set(context.driver, "first-name", first)
    _react_set(context.driver, "last-name", last)


@when("I click continue")
def step_click_continue(context):
    context.driver.find_element(By.ID, "continue").click()


@then("I should be on the checkout overview page")
def step_on_overview(context):
    WebDriverWait(context.driver, 12).until(EC.url_contains("checkout-step-two"))
    assert "checkout-step-two" in context.driver.current_url, (
        f"Expected overview page, got: {context.driver.current_url}"
    )


@then('I should see a checkout error containing "{text}"')
def step_checkout_error(context, text):
    error = WebDriverWait(context.driver, 12).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )
    assert text.lower() in error.text.lower(), (
        f"Expected error containing '{text}', got: '{error.text}'"
    )


@then('the overview should show "{item}" at "{price}"')
def step_overview_item_price(context, item, price):
    items = context.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
    assert len(items) == 1, f"Expected 1 item in overview, found {len(items)}"
    item_name = context.driver.find_element(By.CSS_SELECTOR, ".inventory_item_name").text
    assert item in item_name, f"Expected '{item}' in item name, got: '{item_name}'"
    item_price = context.driver.find_element(By.CSS_SELECTOR, ".inventory_item_price").text
    assert price in item_price, f"Expected price '{price}', got: '{item_price}'"


@when("I click finish using broken locator")
def step_click_finish_broken(context):
    WebDriverWait(context.driver, 12).until(EC.url_contains("checkout-step-two"))
    finish_btn = context.heal("checkout_finish")
    context.driver.execute_script("arguments[0].click();", finish_btn)
    WebDriverWait(context.driver, 12).until(EC.url_contains("checkout-complete"))


@then("I should see the order confirmation message")
def step_order_confirmation(context):
    header = context.driver.find_element(By.CSS_SELECTOR, ".complete-header").text
    assert "thank you" in header.lower(), (
        f"Expected confirmation message, got: '{header}'"
    )
