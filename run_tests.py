"""
Entry point — Qwen-Assisted Self-Healing Web Test Automation
Target  : SauceDemo (https://www.saucedemo.com)
Course  : CSE534 Software Quality Assurance
Author  : Shuvo Sarkar  (ID: 2616457650)
"""

import sys
import os
import logging

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

os.makedirs("reports", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join("reports", "run.log"), mode="w", encoding="utf-8"),
    ],
)

from reporter import Reporter
from qwen_client import QwenClient
from tests.test_login import LoginTest
from tests.test_inventory import InventoryTest
from tests.test_cart import CartTest
from tests.test_checkout import CheckoutTest

BANNER = """
==============================================================
   Qwen-Assisted Self-Healing Web Test Automation
   Platform : SauceDemo  (https://www.saucedemo.com)
   Course   : CSE534 - Software Quality Assurance
==============================================================
"""


def main():
    print(BANNER)
    reporter = Reporter()
    qwen = QwenClient()

    try:
        print("-" * 62)
        print("  [1/4]  Login Tests  (TC01-TC03, TC08-TC11)")
        print("-" * 62)
        LoginTest().run_all(reporter, qwen)

        print("\n" + "-" * 62)
        print("  [2/4]  Inventory Tests  (TC12-TC17)")
        print("-" * 62)
        InventoryTest().run_all(reporter, qwen)

        print("\n" + "-" * 62)
        print("  [3/4]  Cart Tests  (TC04-TC07, TC18-TC21)")
        print("-" * 62)
        CartTest().run_all(reporter, qwen)

        print("\n" + "-" * 62)
        print("  [4/4]  Checkout Tests  (TC22-TC27)")
        print("-" * 62)
        CheckoutTest().run_all(reporter, qwen)
    finally:
        reporter.generate()


if __name__ == "__main__":
    main()
