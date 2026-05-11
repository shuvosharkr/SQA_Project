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

    def _is_semantic_match(self, element, element_description: str, original_tag: str):
        """
        Validate that healed element semantically matches what we expected.
        
        Examples:
        - "sort dropdown" → healed element must be <select> or role=listbox
        - "login button" → healed element must be <button> or <input type=submit>
        - "cart link" → healed element must be <a> tag
        """
        desc_lower = element_description.lower()
        tag_name = element.tag_name.lower()
        element_type = element.get_attribute("type") or ""
        
        # Rule 1: Sort/Dropdown elements must be <select>
        if any(k in desc_lower for k in ("sort", "dropdown", "select")):
            if tag_name not in ("select",):
                logger.warning(f"    ⚠️  Expected <select>, got <{tag_name}>")
                return False
        
        # Rule 2: Elements described explicitly as buttons must be <button> or <input>
        if any(k in desc_lower for k in ("button", "submit", "click")):
            if tag_name not in ("button", "input"):
                logger.warning(f"    ⚠️  Expected button/input, got <{tag_name}>")
                return False

        # Rule 3: Links must be <a> tags; cart links must href to /cart
        if "link" in desc_lower:
            if tag_name != "a":
                logger.warning(f"    ⚠️  Expected <a>, got <{tag_name}>")
                return False
            if "cart" in desc_lower:
                href = (element.get_attribute("href") or "").lower()
                elem_class = (element.get_attribute("class") or "").lower()
                if "cart" not in href and "cart" not in elem_class:
                    logger.warning(f"    ⚠️  Cart link href/class does not reference cart (href='{href}')")
                    return False

        # Rule 4: Named input fields must be <input>
        if any(k in desc_lower for k in ("username", "password", "email", "first name", "last name", "zip", "postal")):
            if tag_name != "input":
                logger.warning(f"    ⚠️  Expected <input>, got <{tag_name}>")
                return False
        
        return True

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
                
                # SEMANTIC VALIDATION: Check if element type matches expected
                if not self._is_semantic_match(elem, element_description, failed_locator[0]):
                    logger.warning(
                        f"  [REJECTED] '{element_name}'  ->  {new_type}='{new_value}'  "
                        f"(semantic mismatch with '{element_description}')"
                    )
                    # Heuristic fallback after rejection
                    heuristic = self.qwen._heuristic_suggest(page_html, failed_locator, element_description)
                    if heuristic:
                        h_type, h_value = heuristic
                        h_by = BY_MAP.get(h_type.lower(), By.CSS_SELECTOR)
                        try:
                            h_elem = WebDriverWait(self.driver, self.timeout).until(
                                EC.presence_of_element_located((h_by, h_value))
                            )
                            if self._is_semantic_match(h_elem, element_description, failed_locator[0]):
                                elapsed = round(time.time() - t0, 2)
                                logger.info(
                                    f"  [HEALED] '{element_name}'  ->  {h_type}='{h_value}'  "
                                    f"(heuristic fallback, heal time: {elapsed}s)"
                                )
                                self.heal_log.append({
                                    "element":         element_name,
                                    "failed_locator":  f"{failed_locator[0]}='{failed_locator[1]}'",
                                    "healed_locator":  f"{h_type}='{h_value}'",
                                    "status":          "HEALED",
                                    "heal_time_s":     elapsed,
                                })
                                return h_elem, True, heuristic
                        except (NoSuchElementException, TimeoutException):
                            pass
                    self.heal_log.append({
                        "element":         element_name,
                        "failed_locator":  f"{failed_locator[0]}='{failed_locator[1]}'",
                        "healed_locator":  f"{new_type}='{new_value}'",
                        "status":          "REJECTED_SEMANTIC",
                        "heal_time_s":     elapsed,
                    })
                    return None, False, None
                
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
