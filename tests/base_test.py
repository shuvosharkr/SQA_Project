import sys
import os
import time
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config import OPENROUTER_API_KEY, LLM_MODEL
from qwen_client import QwenClient
from self_healer import SelfHealer

logger = logging.getLogger(__name__)


class BaseTest:
    driver   = None
    healer   = None
    reporter = None

    def setup(self, reporter):
        self.reporter = reporter

        opts = Options()
        opts.add_argument("--start-maximized")
        opts.add_argument("--disable-notifications")
        opts.add_experimental_option("excludeSwitches", ["enable-logging"])
        # opts.add_argument("--headless=new")  # uncomment to run headless

        self.driver = webdriver.Chrome(options=opts)

        qwen = QwenClient(
            api_key=OPENROUTER_API_KEY,
            model=LLM_MODEL,
        )
        self.healer = SelfHealer(self.driver, qwen)

    def teardown(self):
        if self.healer:
            self.reporter.record_heals(self.healer.heal_log)
        if self.driver:
            self.driver.quit()

    def run_test(self, name: str, fn):
        start = time.time()
        print(f"\n  >> {name}")
        try:
            fn()
            duration = time.time() - start
            self.reporter.record_test(name, "PASSED", duration)
            logger.info(f"  [PASS] {name}  ({duration:.2f}s)")
        except Exception as exc:
            duration = time.time() - start
            self.reporter.record_test(name, "FAILED", duration, str(exc))
            logger.error(f"  [FAIL] {name}  —  {exc}")
