# 🏗️ Architecture & Integration Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      YOUR TEST SUITE                            │
│              (run_tests.py, test_*.py files)                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
            ┌────────────────────────┐
            │   Selenium WebDriver   │
            │  (Browser Automation)  │
            └────────────┬───────────┘
                         │
              ┌──────────┴──────────┐
              │                     │
              ↓                     ↓
        ✅ Test Pass        ❌ Test Failure
                                   │
                    ┌──────────────┴───────────────┐
                    │                              │
              Exception caught                 Catch specific
                (Element not found,            exceptions
                 assertions, etc.)            (ElementNotFound,
                                              TimeoutException,
                                              AssertionError)
                    │                              │
                    └──────────────┬───────────────┘
                                   ↓
                    ┌──────────────────────────┐
                    │   QwenClient.suggest()   │  ← Your Enhanced Class
                    └──────────────┬───────────┘
                                   │
                    ┌──────────────┴──────────────────────────┐
                    │                                         │
            ╔═══════▼═══════╗              ╔════════════════╗
            ║  TRY QWEN API │  (Optional)  ║ Credentials ok?║
            ╚═══════╤═══════╝              ╚════════════════╝
                    │ No/Failed
                    ↓
            ╔═══════════════╗  Available on
            ║ TRY HF MODEL  │  Linux/Mac/Win
            ║  (Main Path)  │  (Recommended)
            ╚═══════╤═══════╝
                    │ No/Failed
                    ↓
            ╔═════════════════╗  Always works
            ║ USE HEURISTICS  │  (No setup)
            ║ (BeautifulSoup) │
            ╚═══════╤═════════╝
                    │ Success
                    ↓
        ┌───────────────────────┐
        │   New Locator Found   │
        │   (id, name, xpath, ..)
        └───────────┬───────────┘
                    ↓
        ┌──────────────────────────┐
        │  Retry Test with New     │
        │  Locator                 │
        └───────────┬──────────────┘
                    │
            ┌───────┴────────┐
            │                │
            ↓                ↓
       ✅ HEALED        ❌ Still Failed
       (Test passes)    (Log failure)
            │                │
            └────┬───────────┘
                 ↓
        Continue next test
```

---

## Fallback Chain Details

### Level 1: Qwen API 🌐
```python
IF QWEN_AUTH_TOKEN and QWEN_COOKIE in .env:
    → Send HTTP request to chat.qwen.ai
    → Parse SSE response
    → Return (locator_type, locator_value)
    → ✅ Fallback to Level 2 if fails
```

**Pros:** Best quality, cloud-based
**Cons:** Requires token, needs internet, slower
**Time:** ~3-5 seconds

### Level 2: Hugging Face Model 🤖
```python
IF transformers installed:
    → Load model (first time only)
    → Tokenize prompt
    → Generate response
    → Parse locator from output
    → ✅ Fallback to Level 3 if fails
```

**Pros:** Good quality, no token needed, faster, local
**Cons:** Requires GPU/CPU, first load takes time
**Time:** ~1-3 seconds (cached)

### Level 3: BeautifulSoup Heuristics 🔧
```python
Always available:
    → Parse HTML with BeautifulSoup
    → Match element by ID, name, class, xpath
    → Use keyword matching
    → Return best guess
```

**Pros:** Always works, instant, no setup
**Cons:** Lower quality, pattern-based only
**Time:** <100ms

---

## Data Flow Example

```
Test: "Add first product to cart"
  └─ Locator: ("css selector", ".add-to-cart-btn")
     └─ Expected: Click button to add item
        └─ Error: ElementNotFound ❌

QwenClient.suggest_locator() called:
  │
  ├─ Check: QWEN_AUTH_TOKEN? → No
  │
  ├─ Check: transformers installed? → Yes
  │  │
  │  └─ Load HF model: "Qwen/Qwen2.5-Coder-7B"
  │      (First time takes 30-60 seconds)
  │
  ├─ Prompt model:
  │  │ "Find button to add Backpack product to cart in this HTML"
  │  └─ Context: HTML snippet from page + failed locator
  │
  ├─ Model generates:
  │  │ LOCATOR_TYPE: id
  │  │ LOCATOR_VALUE: add-to-cart-sauce-labs-backpack
  │
  └─ Return: ("id", "add-to-cart-sauce-labs-backpack")

Test retries with new locator:
  └─ SUCCESS ✅ → Test continues
```

---

## Configuration Scenarios

### Scenario 1: Minimal Setup (Recommended)
```
Goal: Use HF model with no token needed

Setup:
  1. pip install transformers torch
  2. Leave .env empty (or create from .env.example)
  3. Run: python run_tests.py

Flow:
  1. Test fails
  2. Try Qwen API → Skip (no token)
  3. Try HF Model → Load Qwen-7B → Success ✅
  4. Retry test with new locator

Cost: Download once (~7GB), then local only
```

### Scenario 2: With Qwen API + HF Backup
```
Goal: Use Qwen API when available, HF as backup

Setup:
  1. Get QWEN_AUTH_TOKEN from chat.qwen.ai
  2. Get QWEN_COOKIE from browser DevTools
  3. Add to .env
  4. pip install transformers torch

Flow:
  1. Test fails
  2. Try Qwen API → Success? ✅ Use it
  3. If fails → Try HF Model → Load → Use it
  4. If both fail → Use heuristics

Cost: API calls if used, + bandwidth
```

### Scenario 3: CPU Only (No GPU)
```
Goal: Use HF model on CPU

Setup:
  1. pip install transformers torch
  2. Run: python run_tests.py

Flow:
  Same as Scenario 1, but slower (~3-5s per suggestion)

Trade-off: Slower but works anywhere
```

### Scenario 4: Low Memory (4GB VRAM)
```
Goal: Run HF model with limited memory

Setup:
  1. pip install transformers torch bitsandbytes
  2. Leave .env empty (uses 4-bit quantization)
  3. Run: python run_tests.py

Flow:
  Same, but model uses ~4GB instead of 6GB

Code handles this automatically!
```

---

## Class Diagram

```
┌─────────────────────────────────────────────────┐
│            QwenClient                           │
├─────────────────────────────────────────────────┤
│ Attributes:                                     │
│ • auth_token: str                               │
│ • cookie: str                                   │
│ • model: str (Qwen model name)                  │
│ • hf_model_name: str (HF model)                 │
│ • hf_model: Optional[Model]                     │
│ • hf_tokenizer: Optional[Tokenizer]             │
│ • use_real_qwen: bool                           │
│ • use_hf: bool                                  │
│ • hf_loaded: bool                               │
├─────────────────────────────────────────────────┤
│ Methods:                                        │
│ + suggest_locator(html, locator, desc) → tuple │
│   ├─ Main entry point                          │
│   └─ Calls fallback chain                      │
│                                                │
│ - _qwen_suggest(...) → tuple | None            │
│   └─ Try Qwen API                              │
│                                                │
│ - _hf_suggest(...) → tuple | None              │
│   └─ Try HF Model (NEW)                        │
│                                                │
│ - _heuristic_suggest(...) → tuple | None       │
│   └─ Use BeautifulSoup                         │
│                                                │
│ - _load_hf_model() → bool                       │
│   └─ Lazy load HF model (NEW)                  │
└─────────────────────────────────────────────────┘
```

---

## Integration with Your Tests

### Before Enhancement
```python
# Only two options
from qwen_client import QwenClient

client = QwenClient(
    auth_token=os.getenv("QWEN_AUTH_TOKEN"),
    cookie=os.getenv("QWEN_COOKIE")
)

# If Qwen API unavailable:
#   → Falls back to BeautifulSoup (basic)
```

### After Enhancement
```python
# Three options with priority
from qwen_client import QwenClient

client = QwenClient(
    auth_token=os.getenv("QWEN_AUTH_TOKEN", ""),
    cookie=os.getenv("QWEN_COOKIE", ""),
    hf_model=os.getenv("HF_MODEL_NAME", ""),
    use_hf=True  # NEW: enable HF support
)

# Auto-selects: Qwen API → HF Model → Heuristics
# No code changes needed in your tests!
```

---

## Performance Characteristics

### Model Loading
```
First Use:
  • Download: 5-15 GB (depends on model)
  • Load into memory: 30-60 seconds
  • Total overhead: ~1-2 minutes (one-time)

Cached Runs:
  • Model already in memory: <100ms
  • Per suggestion: 1-3 seconds
```

### Per Test Failure
```
Method              Time        Quality
─────────────────────────────────────────
Qwen API            3-5s        ⭐⭐⭐⭐⭐
HF Model            1-3s        ⭐⭐⭐⭐
Heuristics          <100ms      ⭐⭐
```

### Test Suite Impact
```
SauceDemo tests (~10 tests):

Scenario 1: No failures
  • Time impact: 0
  • Model loaded: No

Scenario 2: 2-3 failures (typical)
  • First run: +2-3 minutes (model load) + 6-9s (suggestions)
  • Subsequent runs: +6-9s (suggestions only)

Scenario 3: 10+ failures (stress test)
  • First run: +2-3 minutes + 30-60s
  • Subsequent: +30-60s
```

---

## Error Handling

```python
suggest_locator()
├─ API/Network/Model errors caught
├─ Errors logged (not thrown)
├─ Automatically tries next fallback
└─ Always returns something (or None gracefully)
```

---

## What Happens If...

| Situation | Result |
|-----------|--------|
| Qwen API fails | ✅ Try HF Model |
| Qwen token invalid | ✅ Try HF Model |
| HF model not installed | ✅ Use heuristics |
| transformers library missing | ✅ Use heuristics (auto-detect) |
| GPU not available | ✅ Use CPU (slower) |
| HF model download fails | ✅ Use heuristics |
| All fail | ✅ Return None, test logs failure |
| No Internet | ✅ Use local model or heuristics |

---

## Files & Documentation

| File | Purpose |
|------|---------|
| `qwen_client.py` | Enhanced client with HF support |
| `QUICKSTART.md` | 5-minute setup guide |
| `HUGGINGFACE_SETUP.md` | Detailed setup & models |
| `CHANGES_SUMMARY.md` | What changed (this flow) |
| `.env.example` | Config template |
| `test_setup.py` | Verify installation |

---

## Next Steps

1. ✅ Read: `QUICKSTART.md` (5 minutes)
2. ✅ Install: `pip install transformers torch`
3. ✅ Test: `python test_setup.py`
4. ✅ Run: `python run_tests.py`

Your system is now **triple-redundant** for locator suggestions! 🎉
