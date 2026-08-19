# Qwen-Assisted Self-Healing Web Test Automation

This project demonstrates a Selenium-based web test automation workflow for SauceDemo that automatically repairs broken element locators using a Qwen-assisted self-healing mechanism.

## Overview

The framework includes:

- Selenium UI tests for login, inventory, cart, and checkout flows
- Intentionally broken locators to simulate real-world UI drift
- A self-healing layer that attempts to recover failed selectors
- An LLM-based locator suggestion path using Qwen/Hugging Face or heuristic fallback
- Automated report generation in the `reports/` folder

## Project Structure

- `run_tests.py` — main test runner
- `config.py` — base URL, credentials, broken locator definitions, and model settings
- `qwen_client.py` — Qwen client and locator suggestion logic
- `self_healer.py` — locator recovery flow and semantic validation
- `reporter.py` — CSV and JSON report generation
- `tests/` — test modules for login, inventory, cart, and checkout flows
- `reports/` — generated execution results and healing logs

## Features

- Selenium UI automation against SauceDemo
- Broken selector simulation for test robustness
- LLM-assisted repair of invalid locators
- Heuristic fallback when LLM-based healing is unavailable
- Semantic validation to reject mismatched element types
- CSV/JSON reporting of pass/fail and healing outcomes

## Requirements

Python 3.10+ recommended.

Install project dependencies:

```bash
pip install -r requirements.txt
```

Additional browser setup:

- Chrome/Chromium must be installed
- ChromeDriver must be available in PATH or compatible with your Chrome version

## Configuration

The app reads environment variables from a `.env` file if present.

Example:

```env
OPENROUTER_API_KEY=your_api_key_here
LLM_MODEL=qwen/qwen3-coder:free
USE_HF_MODEL=true
```

If you are using local Hugging Face models, you may also set:

```env
HF_MODEL_NAME=/path/to/your/model
```

## Running the Test Suite

From the project root:

```bash
python run_tests.py
```

This executes the full suite across:

- Login tests
- Inventory tests
- Cart tests
- Checkout tests

## Reports

After each run, the framework writes reports under `reports/`:

- `test_results_<timestamp>.csv`
- `heal_events_<timestamp>.csv`
- `full_report_<timestamp>.json`

These provide detailed pass/fail results and self-healing actions.

## Notes

This project is designed for academic/experimental use in software quality assurance and automated testing research. It intentionally introduces broken selectors to validate self-healing behavior under realistic UI changes.

## License

This project is for educational and research purposes.
