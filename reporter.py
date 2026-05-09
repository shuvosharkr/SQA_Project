import csv
import json
import os
from datetime import datetime

REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")


class Reporter:
    def __init__(self):
        os.makedirs(REPORTS_DIR, exist_ok=True)
        self.test_results = []
        self.heal_events  = []
        self.ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    def record_test(self, test_name: str, status: str, duration: float, error: str = ""):
        self.test_results.append({
            "test_name":  test_name,
            "status":     status,
            "duration_s": round(duration, 2),
            "error":      error,
            "timestamp":  datetime.now().isoformat(),
        })

    def record_heals(self, heal_log: list):
        self.heal_events.extend(heal_log)

    def generate(self):
        self._write_test_csv()
        self._write_heal_csv()
        self._write_json()
        self._print_summary()

    # ------------------------------------------------------------------

    def _write_test_csv(self):
        path = os.path.join(REPORTS_DIR, f"test_results_{self.ts}.csv")
        fields = ["test_name", "status", "duration_s", "error", "timestamp"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(self.test_results)

    def _write_heal_csv(self):
        path = os.path.join(REPORTS_DIR, f"heal_events_{self.ts}.csv")
        fields = ["element", "failed_locator", "healed_locator", "status", "heal_time_s"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(self.heal_events)

    def _write_json(self):
        path = os.path.join(REPORTS_DIR, f"full_report_{self.ts}.json")
        report = {
            "generated_at": datetime.now().isoformat(),
            "summary":      self._summary(),
            "test_results": self.test_results,
            "heal_events":  self.heal_events,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    def _summary(self) -> dict:
        total   = len(self.test_results)
        passed  = sum(1 for r in self.test_results if r["status"] == "PASSED")
        failed  = total - passed
        healed  = sum(1 for h in self.heal_events if h["status"] == "HEALED")
        h_fail  = sum(1 for h in self.heal_events if h["status"] == "FAILED")
        rate    = f"{healed / len(self.heal_events) * 100:.1f}%" if self.heal_events else "N/A"
        return {
            "total_tests":       total,
            "passed":            passed,
            "failed":            failed,
            "healing_attempts":  len(self.heal_events),
            "healed":            healed,
            "heal_failed":       h_fail,
            "heal_success_rate": rate,
        }

    def _print_summary(self):
        s = self._summary()
        bar = "=" * 62
        print(f"\n{bar}")
        print("   REPORT  —  Qwen-Assisted Self-Healing Test Automation")
        print(bar)
        print(f"   Total Tests      : {s['total_tests']}")
        print(f"   Passed           : {s['passed']}")
        print(f"   Failed           : {s['failed']}")
        print(f"   Healing Attempts : {s['healing_attempts']}")
        print(f"   Healed           : {s['healed']}")
        print(f"   Heal Failed      : {s['heal_failed']}")
        print(f"   Heal Success Rate: {s['heal_success_rate']}")
        print(bar)
        print(f"   Reports saved to: {REPORTS_DIR}")
        print(bar + "\n")
