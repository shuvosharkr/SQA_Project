import time
from behave import when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@when("I add the backpack to cart using broken locator")
def step_add_backpack_broken(context):
    add_btn = context.heal("add_to_cart_backpack")
    context.driver.execute_script("arguments[0].click();", add_btn)
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack"))
    )


@then('the cart badge should show "{count}"')
def step_cart_badge(context, count):
    badge = WebDriverWait(context.driver, 8).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".shopping_cart_badge"))
    )
    assert badge.text == count, f"Expected badge '{count}', got '{badge.text}'"


@then("the remove button should be visible")
def step_remove_button_visible(context):
    remove = context.driver.find_element(By.ID, "remove-sauce-labs-backpack")
    assert remove.is_displayed(), "Remove button is not visible"


@when("I navigate to the cart using broken locator")
def step_navigate_cart_broken(context):
    cart = context.heal("cart_link")
    context.driver.execute_script("arguments[0].click();", cart)
    WebDriverWait(context.driver, 8).until(EC.url_contains("/cart"))


@then("I should be on the cart page")
def step_assert_cart_page(context):
    assert "/cart" in context.driver.current_url, (
        f"Expected cart page, got: {context.driver.current_url}"
    )


@then("the cart should contain 1 item")
def step_cart_one_item(context):
    items = context.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
    assert len(items) == 1, f"Expected 1 item in cart, found {len(items)}"


@when("I remove the backpack from the cart")
def step_remove_backpack(context):
    remove_btn = WebDriverWait(context.driver, 5).until(
        EC.element_to_be_clickable((By.ID, "remove-sauce-labs-backpack"))
    )
    remove_btn.click()
    WebDriverWait(context.driver, 8).until(
        lambda d: len(d.find_elements(By.CSS_SELECTOR, ".cart_item")) == 0
    )


@then("the cart should be empty")
def step_cart_empty(context):
    items = context.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
    assert len(items) == 0, f"Expected empty cart, found {len(items)} item(s)"


@when("I add 2 products to the cart")
def step_add_two_products(context):
    add_btns = WebDriverWait(context.driver, 10).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "button.btn_primary.btn_inventory")
        )
    )
    assert len(add_btns) >= 2, f"Need at least 2 add-to-cart buttons, found {len(add_btns)}"
    context.driver.execute_script("arguments[0].click();", add_btns[0])
    time.sleep(0.5)
    add_btns = context.driver.find_elements(
        By.CSS_SELECTOR, "button.btn_primary.btn_inventory"
    )
    context.driver.execute_script("arguments[0].click();", add_btns[0])


@when("I refresh the page")
def step_refresh_page(context):
    context.driver.refresh()
    WebDriverWait(context.driver, 10).until(EC.url_contains("inventory"))


@when("I click continue shopping")
def step_continue_shopping(context):
    context.driver.find_element(By.ID, "continue-shopping").click()
    WebDriverWait(context.driver, 8).until(EC.url_contains("inventory"))


@when("I click the checkout button using broken locator")
def step_checkout_broken(context):
    checkout_btn = context.heal("checkout_button")
    context.driver.execute_script("arguments[0].click();", checkout_btn)
    WebDriverWait(context.driver, 8).until(EC.url_contains("checkout-step-one"))


@then("I should be on the checkout info page")
def step_on_checkout_info(context):
    assert "checkout-step-one" in context.driver.current_url, (
        f"Expected checkout info page, got: {context.driver.current_url}"
    )


@then("the cart should have no badge")
def step_no_cart_badge(context):
    badges = context.driver.find_elements(By.CSS_SELECTOR, ".shopping_cart_badge")
    assert len(badges) == 0, f"Expected no cart badge, found {len(badges)}"
