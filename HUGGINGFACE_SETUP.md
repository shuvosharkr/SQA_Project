# Hugging Face Model Setup Guide

This project now supports **three fallback modes** for test locator suggestion:

## Fallback Chain (Priority Order)

1. **Qwen API** (if `QWEN_AUTH_TOKEN` + `QWEN_COOKIE` in `.env`)
   - Uses cloud API → best quality, requires credentials

2. **Hugging Face Local Model** (if transformers installed)
   - Runs locally on your GPU/CPU → no credentials needed, flexible

3. **BeautifulSoup Heuristics** (always available)
   - Lightweight pattern matching → no model needed

---

## Option 1: Quick Setup with Hugging Face

### Prerequisites
- Python 3.9+ 
- GPU recommended (NVIDIA with CUDA, or use CPU with 8GB+ RAM)

### Step 1: Install Hugging Face Dependencies

```bash
pip install transformers>=4.40.0 torch>=2.0.0
```

**Optional (for memory efficiency):**
```bash
pip install bitsandbytes>=0.43.0
```

### Step 2: Configure in `.env`

Create/update `.env` file in your project root:

```env
# Optional: Specify Hugging Face model (if not set, uses default below)
HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct

# Optional: Qwen API credentials (leave empty to skip)
QWEN_AUTH_TOKEN=
QWEN_COOKIE=
```

### Step 3: Recommended Hugging Face Models

#### For Your Use Case (Test Locator Suggestion):

| Model | Size | Speed | Quality | VRAM | Recommendation |
|-------|------|-------|---------|------|---|
| `Qwen/Qwen2.5-Coder-7B-Instruct` | 7B | Fast | ⭐⭐⭐⭐ | 6GB | ✅ **BEST** (default) |
| `mistralai/Mistral-7B-Instruct-v0.2` | 7B | Fast | ⭐⭐⭐ | 6GB | Good alternative |
| `deepseek-ai/deepseek-coder-6.7b-instruct` | 6.7B | Fast | ⭐⭐⭐⭐ | 5GB | Good for code |
| `Qwen/Qwen2.5-Coder-14B-Instruct` | 14B | Slower | ⭐⭐⭐⭐⭐ | 12GB | Better quality |
| `meta-llama/Llama-2-7b-chat-hf` | 7B | Fast | ⭐⭐⭐ | 6GB | General purpose |

**Note:** First download of model (~5-15 GB) happens on first run - be patient!

---

## Option 2: Setup with Your Existing Qwen Setup

If you already have local Qwen loaded (as in your notebook):

```python
from qwen_client import QwenClient

# Use local Qwen2.5-Coder-7B model
client = QwenClient(
    hf_model="Qwen/Qwen2.5-Coder-7B-Instruct",
    use_hf=True
)
```

---

## Option 3: Memory-Efficient Setup (Low VRAM)

If you have limited GPU memory (<6GB):

```env
# Use quantized 4-bit model (requires bitsandbytes)
HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct
```

The code **automatically applies 4-bit quantization** if `bitsandbytes` is installed.

For even lighter models:
```env
HF_MODEL_NAME=distilgpt2
```

---

## Usage Example

```python
from qwen_client import QwenClient
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize client - auto-uses best available method
client = QwenClient(
    auth_token=os.getenv("QWEN_AUTH_TOKEN", ""),
    cookie=os.getenv("QWEN_COOKIE", ""),
    hf_model=os.getenv("HF_MODEL_NAME", ""),
    use_hf=True  # Enable HF fallback
)

# Get suggestion (will try: Qwen API → HF Model → Heuristics)
locator = client.suggest_locator(
    page_html=html_content,
    failed_locator=("css selector", ".broken-class"),
    element_description="login button"
)

print(f"Suggested: {locator}")  # e.g., ('id', 'login-btn')
```

---

## Troubleshooting

### "transformers not installed"
```bash
pip install transformers torch
```

### Model download stuck
- First download is large (5-15GB) - this is normal
- Check internet connection
- Ensure you have disk space

### Out of Memory (OOM)
- Use 4-bit quantization (install `bitsandbytes`)
- Use smaller model: `mistralai/Mistral-7B-Instruct-v0.2`
- Run on GPU instead of CPU

### GPU not detected
```bash
python -c "import torch; print(torch.cuda.is_available())"
```
If False, reinstall torch for your CUDA version:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## Performance Comparison

| Method | Speed | Quality | Requirements |
|--------|-------|---------|--------------|
| **Qwen API** | ⚡ Fast | ⭐⭐⭐⭐⭐ | Internet + Token |
| **HF Model** | ⚡⚡ Faster | ⭐⭐⭐⭐ | GPU + VRAM |
| **Heuristics** | ⚡⚡⚡ Instant | ⭐⭐ | None |

---

## Recommended Setup for Your Project

```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install transformers>=4.40.0 torch>=2.0.0 bitsandbytes>=0.43.0

# 2. Create .env
echo "HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct" > .env

# 3. Run tests (will auto-load model on first failure)
python run_tests.py
```

The system will:
1. Load model automatically on first test failure ✅
2. Use 4-bit quantization for memory efficiency ✅
3. Fall back to heuristics if needed ✅

---

## Advanced: Switch Models at Runtime

```python
client = QwenClient(hf_model="mistralai/Mistral-7B-Instruct-v0.2", use_hf=True)
```

---

**Questions?** Check logs with detailed output:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```
