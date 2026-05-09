"""
Run Behave with JSON formatter and convert results to CSV.
Usage: python generate_report.py
Output: bdd_report.csv
"""

import json
import csv
import subprocess
import sys
import os

JSON_OUT = "bdd_results.json"
HEAL_OUT = "heal_events.json"
CSV_OUT  = "bdd_report.csv"


def run_behave():
    print("Running BDD tests (JSON mode)...")
    result = subprocess.run(
        [sys.executable, "-m", "behave", "features/", "--format", "json",
         "--outfile", JSON_OUT, "--no-capture"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    return result.returncode


def parse_and_write_csv():
    with open(JSON_OUT, encoding="utf-8") as f:
        features = json.load(f)

    # Load heal events saved by environment.py
    heal_map = {}
    if os.path.exists(HEAL_OUT):
        with open(HEAL_OUT, encoding="utf-8") as f:
            heal_map = json.load(f)

    rows = []
    for feature in features:
        feature_name = feature.get("name", "")
        for scenario in feature.get("elements", []):
            if scenario.get("type") != "scenario":
                continue

            name = scenario.get("name", "")
            tags = ", ".join(scenario.get("tags", []))
            steps = scenario.get("steps", [])

            # Overall status
            statuses = [s.get("result", {}).get("status", "skipped") for s in steps]
            if "failed" in statuses:
                status = "failed"
            elif "error" in statuses or "undefined" in statuses:
                status = "error"
            elif all(s == "passed" for s in statuses):
                status = "passed"
            else:
                status = "skipped"

            # Total duration
            duration_s = sum(s.get("result", {}).get("duration", 0) for s in steps)

            # Error messages
            error_msgs = []
            for s in steps:
                err = s.get("result", {}).get("error_message", "")
                if err:
                    error_msgs.append(err.splitlines()[0][:120])
            error_text = " | ".join(error_msgs)

            # Heal events for this scenario
            heal_events = heal_map.get(name, [])
            heal_count = len(heal_events)
            heal_summary = "; ".join(
                f"{h['element']}: {h['failed_locator']} → {h['healed_locator']}"
                for h in heal_events
            )

            rows.append({
                "Feature":      feature_name,
                "Scenario":     name,
                "Tags":         tags,
                "Status":       status,
                "Duration (s)": f"{duration_s:.2f}",
                "Heals":        heal_count,
                "Heal Details": heal_summary,
                "Error":        error_text,
            })

    fieldnames = ["Feature", "Scenario", "Tags", "Status", "Duration (s)", "Heals", "Heal Details", "Error"]
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    total  = len(rows)
    passed = sum(1 for r in rows if r["Status"] == "passed")
    failed = sum(1 for r in rows if r["Status"] == "failed")
    errors = sum(1 for r in rows if r["Status"] == "error")
    healed = sum(int(r["Heals"]) for r in rows)

    print(f"\n{'='*55}")
    print(f"  BDD Report saved to: {CSV_OUT}")
    print(f"{'='*55}")
    print(f"  Total scenarios : {total}")
    print(f"  Passed          : {passed}")
    print(f"  Failed          : {failed}")
    print(f"  Errors          : {errors}")
    print(f"  Total heals     : {healed}")
    print(f"{'='*55}\n")

    print(f"{'Scenario':<52} {'Status':<8} {'Heals':>5}  Heal Details")
    print("-" * 120)
    for r in rows:
        heal_preview = r["Heal Details"][:50] + "..." if len(r["Heal Details"]) > 50 else r["Heal Details"]
        print(f"{r['Scenario']:<52} {r['Status']:<8} {r['Heals']:>5}  {heal_preview}")


if __name__ == "__main__":
    run_behave()
    parse_and_write_csv()
