import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config import OPENROUTER_API_KEY, LLM_MODEL, BROKEN_LOCATORS, ELEMENT_DESCRIPTIONS
from qwen_client import QwenClient
from self_healer import SelfHealer

HEAL_LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "heal_events.json")


def before_all(context):
    # Clear heal log at the start of a full run
    with open(HEAL_LOG_PATH, "w") as f:
        json.dump({}, f)


def before_scenario(context, scenario):
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-notifications")
    opts.add_experimental_option("excludeSwitches", ["enable-logging"])
    opts.add_experimental_option("prefs", {
        "autofill.profile_enabled": False,
        "autofill.credit_card_enabled": False,
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
    })
    context.driver = webdriver.Chrome(options=opts)

    qwen = QwenClient(api_key=OPENROUTER_API_KEY, model=LLM_MODEL)
    context.healer = SelfHealer(context.driver, qwen)

    def heal(key):
        elem, _, _ = context.healer.find_element(
            BROKEN_LOCATORS[key], key, ELEMENT_DESCRIPTIONS[key]
        )
        if elem is None:
            raise AssertionError(f"Self-healing failed for '{key}'")
        return elem

    context.heal = heal


def after_scenario(context, scenario):
    if context.healer.heal_log:
        print(f"\n  Heal events for '{scenario.name}':")
        for h in context.healer.heal_log:
            print(
                f"    [{h['status']}] {h['element']}: "
                f"{h['failed_locator']} -> {h['healed_locator']} "
                f"({h['heal_time_s']}s)"
            )
        # Persist heal events for CSV report
        try:
            with open(HEAL_LOG_PATH, "r") as f:
                all_events = json.load(f)
        except Exception:
            all_events = {}
        all_events[scenario.name] = context.healer.heal_log
        with open(HEAL_LOG_PATH, "w") as f:
            json.dump(all_events, f, indent=2)

    if context.driver:
        context.driver.quit()
