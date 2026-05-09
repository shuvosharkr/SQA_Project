from behave import when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


SORT_VALUES = {
    "Name (A to Z)":       "az",
    "Name (Z to A)":       "za",
    "Price (low to high)": "lohi",
    "Price (high to low)": "hilo",
}


@then("I should see 6 products on the inventory page")
def step_six_products(context):
    items = WebDriverWait(context.driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".inventory_item"))
    )
    assert len(items) == 6, f"Expected 6 products, found {len(items)}"


@when('I sort products by "{sort_option}"')
def step_sort_products(context, sort_option):
    sort_dd = context.heal("sort_dropdown")
    Select(sort_dd).select_by_value(SORT_VALUES[sort_option])


@then("products should be sorted alphabetically A to Z")
def step_sorted_a_to_z(context):
    names = [e.text for e in context.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")]
    assert names == sorted(names), f"Products not sorted A-Z: {names}"


@then("products should be sorted alphabetically Z to A")
def step_sorted_z_to_a(context):
    names = [e.text for e in context.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")]
    assert names == sorted(names, reverse=True), f"Products not sorted Z-A: {names}"


@then("products should be sorted by price ascending")
def step_sorted_price_low(context):
    prices = [
        float(e.text.replace("$", ""))
        for e in context.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")
    ]
    assert prices == sorted(prices), f"Prices not sorted low-to-high: {prices}"


@then("products should be sorted by price descending")
def step_sorted_price_high(context):
    prices = [
        float(e.text.replace("$", ""))
        for e in context.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")
    ]
    assert prices == sorted(prices, reverse=True), f"Prices not sorted high-to-low: {prices}"


@when("I click on the first product")
def step_click_first_product(context):
    first = WebDriverWait(context.driver, 12).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".inventory_item_name"))
    )
    context.expected_product_name = first.text
    context.driver.execute_script("arguments[0].click();", first)


@then("I should be on the product detail page")
def step_on_detail_page(context):
    WebDriverWait(context.driver, 12).until(EC.url_contains("inventory-item"))
    assert "inventory-item" in context.driver.current_url, (
        f"Expected detail page, got: {context.driver.current_url}"
    )


@then("the detail page product name should match")
def step_detail_name_matches(context):
    detail_name = context.driver.find_element(
        By.CSS_SELECTOR, ".inventory_details_name"
    ).text
    assert detail_name == context.expected_product_name, (
        f"Expected '{context.expected_product_name}', got '{detail_name}'"
    )
