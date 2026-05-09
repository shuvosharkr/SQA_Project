# 📋 Quick Reference Card

## 🚀 Fastest Setup (Copy & Paste)

### 1. Install (takes 5 minutes)
```bash
pip install transformers torch
```

### 2. Create .env
```bash
echo "HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct" > .env
```

### 3. Verify
```bash
python test_setup.py
```

### 4. Run Tests
```bash
python run_tests.py
```

✅ **Done!** Model auto-loads on first test failure

---

## 🤖 Available Models

| Model | VRAM | Speed | Quality | Cmd |
|-------|------|-------|---------|-----|
| **Qwen2.5-Coder-7B** (Default) | 6GB | Fast | ⭐⭐⭐⭐ | Default |
| Mistral-7B | 6GB | Fast | ⭐⭐⭐ | `mistralai/Mistral-7B-Instruct-v0.2` |
| DeepSeek-Coder-7B | 5GB | Fast | ⭐⭐⭐⭐ | `deepseek-ai/deepseek-coder-6.7b-instruct` |
| Qwen2.5-Coder-14B | 12GB | Slower | ⭐⭐⭐⭐⭐ | `Qwen/Qwen2.5-Coder-14B-Instruct` |

---

## 🔧 Config Examples

### Default (Recommended)
```env
HF_MODEL_NAME=
```
Uses: `Qwen/Qwen2.5-Coder-7B-Instruct`

### Custom Model
```env
HF_MODEL_NAME=mistralai/Mistral-7B-Instruct-v0.2
```

### With Qwen API
```env
QWEN_AUTH_TOKEN=your_token_here
QWEN_COOKIE=your_cookie_here
HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct
```
Priority: API → HF Model → Heuristics

---

## ⏱️ Timeline

| Action | Time |
|--------|------|
| Install packages | 2-5 min |
| First test (model download + load) | 2-3 min + test time |
| First failure (model loads) | 30-60 sec |
| Suggestion generation | 1-3 sec |
| Subsequent tests | Normal time |

---

## 📊 Fallback Chain

```
Test Fails
  ↓
[Qwen API]  ← If token present
  ✓ Success? Done
  ✗ Try next
  ↓
[HF Model]  ← If transformers installed  
  ✓ Success? Done
  ✗ Try next
  ↓
[Heuristics] ← Always works
  ✓ Done
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: transformers` | `pip install transformers torch` |
| GPU not detected | `pip install torch --index-url https://download.pytorch.org/whl/cu121` |
| Out of memory | `pip install bitsandbytes` |
| Model download stuck | Check disk space (15GB needed) |
| Too slow on CPU | Use GPU or smaller model |

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `QUICKSTART.md` | 5-min setup |
| `HUGGINGFACE_SETUP.md` | Full guide |
| `ARCHITECTURE.md` | How it works |
| `.env.example` | Config template |
| `test_setup.py` | Verify setup |
| `qwen_client.py` | Main client |

---

## 💡 What Changed

✅ **qwen_client.py**: Added HF model support
✅ **requirements.txt**: Added optional HF packages
✅ **Documentation**: New guides + examples
✅ **Test Script**: Verify setup works

**Backward compatible** - all existing code still works!

---

## 🎯 Pro Tips

### Use Local Model (No Credentials)
```bash
# Just install and run
pip install transformers torch
python run_tests.py
```

### Use Qwen API (Best Quality)
```bash
# Get token from chat.qwen.ai DevTools
# Set in .env
QWEN_AUTH_TOKEN=...
QWEN_COOKIE=...
# System uses API first, HF as backup
```

### Ultra-Fast Setup (Heuristics Only)
```bash
# No install needed
python run_tests.py
# Works but lower quality
```

### Memory-Limited (4GB VRAM)
```bash
pip install transformers torch bitsandbytes
# Auto-uses 4-bit quantization
python run_tests.py
```

---

## 🚀 Performance

| Method | Speed | Quality |
|--------|-------|---------|
| Qwen API | 3-5s | Best |
| HF Model | 1-3s | Very Good |
| Heuristics | <1s | Fair |

**First run includes model download: +2-3 min (one-time)**

---

## ✅ Verification Steps

```bash
# 1. Test setup
python test_setup.py

# 2. Check GPU (optional)
python -c "import torch; print(torch.cuda.is_available())"

# 3. Check model (optional)
python -c "from transformers import AutoTokenizer; print('OK')"

# 4. Run tests
python run_tests.py
```

---

## 📞 Need Help?

- 📖 Read `QUICKSTART.md` - Fast setup
- 🏗️ Read `ARCHITECTURE.md` - How it works
- 🔧 Run `test_setup.py` - Debug issues
- ⚙️ Read `HUGGINGFACE_SETUP.md` - Detailed guide

---

## 📝 Summary

| Feature | Status |
|---------|--------|
| Qwen API Support | ✅ Original |
| HF Model Support | ✅ NEW |
| Heuristics Fallback | ✅ Original |
| 4-bit Quantization | ✅ NEW |
| Auto Model Load | ✅ NEW |
| GPU/CPU Support | ✅ NEW |
| Lazy Loading | ✅ NEW |

**Your project now has 3 ways to suggest locators!** 🎉

---

## 🎓 One-Liner Explanations

- **Qwen API**: Cloud-based, best quality, needs token
- **HF Model**: Local GPU/CPU, good quality, free
- **Heuristics**: Pattern-matching, instant, basic

---

## 🎬 Getting Started Right Now

```bash
# Copy these 3 commands:
pip install transformers torch
echo "HF_MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct" > .env
python run_tests.py
```

That's it! ✅
