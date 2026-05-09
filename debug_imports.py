import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
os.makedirs("reports", exist_ok=True)

print("=== DEBUG: Starting imports ===", flush=True)

print("1. Importing Reporter...", flush=True)
try:
    from reporter import Reporter
    print("   ✓ Reporter imported", flush=True)
except Exception as e:
    print(f"   ✗ Reporter failed: {e}", flush=True)
    sys.exit(1)

print("2. Importing LoginTest...", flush=True)
try:
    from tests.test_login import LoginTest
    print("   ✓ LoginTest imported", flush=True)
except Exception as e:
    print(f"   ✗ LoginTest failed: {e}", flush=True)
    sys.exit(1)

print("3. Creating LoginTest instance...", flush=True)
try:
    test = LoginTest()
    print("   ✓ LoginTest instance created", flush=True)
except Exception as e:
    print(f"   ✗ Instance creation failed: {e}", flush=True)
    sys.exit(1)

print("=== DEBUG: All imports successful ===", flush=True)
