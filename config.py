import os
from dotenv import load_dotenv

load_dotenv()

# SauceDemo
BASE_URL = "https://www.saucedemo.com"
VALID_USERNAME = "standard_user"
VALID_PASSWORD = "secret_sauce"

# LLM — Qwen3-Coder via OpenRouter (free at openrouter.ai)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
LLM_MODEL         = os.getenv("LLM_MODEL", "qwen/qwen3-coder:free")

# Intentionally BROKEN locators — trigger self-healing in tests
BROKEN_LOCATORS = {
    # Login
    "username_field":       ("id", "username"),
    "password_field":       ("id", "passwd"),
    "login_button":         ("id", "login-btn"),
    # Cart
    "add_to_cart_backpack": ("css selector", ".add-to-cart-btn"),
    "cart_link":            ("css selector", ".cart-icon"),
    "checkout_button":      ("id", "checkout-btn"),
    # Inventory
    "sort_dropdown":        ("id", "sort_select"),
    # Checkout form
    "checkout_first_name":  ("id", "first_name"),
    "checkout_last_name":   ("id", "last_name"),
    "checkout_zip":         ("id", "zip_code"),
    "checkout_continue":    ("id", "continue_btn"),
    "checkout_finish":      ("id", "finish_btn"),
}

# Human-readable descriptions sent to Qwen3-Coder for context
ELEMENT_DESCRIPTIONS = {
    "username_field":       "username or email text input field on the login page",
    "password_field":       "password input field on the login page",
    "login_button":         "login or submit button on the login page",
    "add_to_cart_backpack": "Add to Cart button for the first product (Sauce Labs Backpack)",
    "cart_link":            "shopping cart icon or link in the navigation bar",
    "checkout_button":      "Checkout button in the shopping cart page",
    "sort_dropdown":        "sort dropdown select element on the inventory page",
    "checkout_first_name":  "first name input field on the checkout information page",
    "checkout_last_name":   "last name input field on the checkout information page",
    "checkout_zip":         "zip or postal code input field on the checkout information page",
    "checkout_continue":    "continue button on the checkout information page",
    "checkout_finish":      "finish button on the checkout overview page to complete the order",
}
