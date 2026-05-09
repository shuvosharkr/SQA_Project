"""
SelfHealer orchestrates locator failure detection and recovery.

Flow:
  find_element() → try primary locator
                 → on failure: capture HTML → ask QwenClient → retry
                 → log result (HEALED / FAILED)
"""

import time
import logging
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

BY_MAP = {
    "id":                By.ID,
    "name":              By.NAME,
    "css selector":      By.CSS_SELECTOR,
    "xpath":             By.XPATH,
    "class name":        By.CLASS_NAME,
    "tag name":          By.TAG_NAME,
    "link text":         By.LINK_TEXT,
    "partial link text": By.PARTIAL_LINK_TEXT,
}


class SelfHealer:
    def __init__(self, driver, qwen_client, wait_timeout: int = 10):
        self.driver = driver
        self.qwen = qwen_client
        self.timeout = wait_timeout
        self.heal_log = []

    def find_element(self, locator: tuple, element_name: str, element_description: str):
        """
        Try to locate an element; on failure attempt self-healing.
        Returns (WebElement | None, was_healed: bool, new_locator | None).
        """
        loc_type, loc_value = locator
        by = BY_MAP.get(loc_type.lower(), By.CSS_SELECTOR)

        try:
            elem = WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((by, loc_value))
            )
            logger.info(f"  [OK]     '{element_name}'  via  {loc_type}='{loc_value}'")
            return elem, False, None

        except (NoSuchElementException, TimeoutException):
            logger.warning(
                f"  [FAIL]   '{element_name}'  via  {loc_type}='{loc_value}'  — locator not found. "
                f"Triggering self-healing..."
            )
            return self._heal(locator, element_name, element_description)

    def _heal(self, failed_locator: tuple, element_name: str, element_description: str):
        page_html = self.driver.page_source
        t0 = time.time()

        suggestion = self.qwen.suggest_locator(page_html, failed_locator, element_description)
        elapsed = round(time.time() - t0, 2)

        if suggestion:
            new_type, new_value = suggestion
            new_by = BY_MAP.get(new_type.lower(), By.CSS_SELECTOR)
            try:
                elem = WebDriverWait(self.driver, self.timeout).until(
                    EC.presence_of_element_located((new_by, new_value))
                )
                logger.info(
                    f"  [HEALED] '{element_name}'  ->  {new_type}='{new_value}'  "
                    f"(heal time: {elapsed}s)"
                )
                self.heal_log.append({
                    "element":         element_name,
                    "failed_locator":  f"{failed_locator[0]}='{failed_locator[1]}'",
                    "healed_locator":  f"{new_type}='{new_value}'",
                    "status":          "HEALED",
                    "heal_time_s":     elapsed,
                })
                return elem, True, suggestion

            except (NoSuchElementException, TimeoutException):
                logger.error(
                    f"  [ERROR]  '{element_name}'  suggested locator {new_type}='{new_value}' "
                    f"also failed."
                )

        self.heal_log.append({
            "element":         element_name,
            "failed_locator":  f"{failed_locator[0]}='{failed_locator[1]}'",
            "healed_locator":  "N/A",
            "status":          "FAILED",
            "heal_time_s":     elapsed,
        })
        return None, False, None
