"""
Qwen/Hugging Face LLM client for self-healing test automation.

Fallback chain (in order):
1. Hugging Face local model — RECOMMENDED (no credentials needed)
2. BeautifulSoup heuristics — lightweight fallback (no model needed)

Setup:
  1. Install: pip install transformers torch
  2. Optional: pip install bitsandbytes (for 4-bit quantization)
  3. Leave .env empty (uses defaults)
"""

import json
import logging
import re
import os

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Try to import transformers for Hugging Face support
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    import torch
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    torch = None
    logger.debug("⚠️  transformers not installed — Hugging Face models disabled")


class QwenClient:
    def __init__(
        self,
        hf_model: str = "",
        use_hf: bool = True,
        **_kwargs,
    ):
        """
        Initialize QwenClient with HF model support.
        
        Args:
            hf_model: HF model name (default: Qwen/Qwen2.5-Coder-7B-Instruct)
            use_hf: Whether to try HF models (default: True)
        """
        env_use_hf = os.getenv("USE_HF_MODEL", "true").lower() != "false"
        self.use_hf = use_hf and HF_AVAILABLE and env_use_hf
        self.hf_model_name = hf_model or os.getenv("HF_MODEL_NAME", "/home/shuvo/models/Qwen2.5-Coder-3B-Instruct")
        self.hf_model = None
        self.hf_tokenizer = None
        self.hf_loaded = False

        if self.use_hf:
            logger.info(f"📦 Will load HF model on first use: {self.hf_model_name}")
        else:
            if not HF_AVAILABLE:
                logger.warning(
                    "⚠️  transformers not installed — only heuristics available.\n"
                    "   Install: pip install transformers torch"
                )
            else:
                logger.warning("⚠️  HF models disabled — using heuristics only")

    def _load_hf_model(self):
        """Lazy-load Hugging Face model on first use."""
        if not self.use_hf:
            return False
        if self.hf_loaded:
            return True

        if not HF_AVAILABLE:
            logger.error("❌ transformers not installed")
            self.use_hf = False
            return False

        try:
            logger.info(f"🚀 Loading Hugging Face model: {self.hf_model_name}")
            logger.info("   (This takes 30-60 seconds on first run...)")
            
            self.hf_tokenizer = AutoTokenizer.from_pretrained(self.hf_model_name)
            
            # Try 4-bit quantization for memory efficiency
            try:
                logger.info("   Attempting 4-bit quantization...")
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
                self.hf_model = AutoModelForCausalLM.from_pretrained(
                    self.hf_model_name,
                    quantization_config=quantization_config,
                    device_map="auto",
                    torch_dtype=torch.float16,
                    low_cpu_mem_usage=True
                )
                logger.info("   ✅ Loaded with 4-bit quantization")
            except Exception as quant_error:
                logger.debug(f"   4-bit quantization failed: {quant_error}")
                logger.info("   Loading model without quantization...")
                self.hf_model = AutoModelForCausalLM.from_pretrained(
                    self.hf_model_name,
                    device_map="auto",
                    torch_dtype=torch.float16
                )
                logger.info("   ✅ Loaded without quantization")

            self.hf_loaded = True
            logger.info(f"✅ Model ready! GPU: {torch.cuda.is_available()}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to load HF model: {e}")
            logger.error("   Try: pip install transformers torch")
            self.use_hf = False
            return False

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def suggest_locator(self, page_html: str, failed_locator: tuple, element_description: str):
        """
        Suggest a new locator using Qwen model ONLY.
        NO HEURISTICS FALLBACK - Must use QWEN or fail.
        
        Returns (locator_type, locator_value) or None if no suggestion found.
        """
        # Heuristic-only mode for baseline comparison
        if os.getenv("HEURISTIC_ONLY", "false").lower() == "true":
            return self._heuristic_suggest(page_html, failed_locator, element_description)

        # Try QWEN HF model ONLY
        if self.use_hf:
            logger.info("🤖 Loading Hugging Face QWEN model...")
            if self._load_hf_model():
                result = self._hf_suggest(page_html, failed_locator, element_description)
                if result:
                    return result
                logger.error("❌ QWEN model failed to suggest locator")
                return None
            else:
                logger.error("❌ Failed to load QWEN model - NOT falling back to heuristics")
                return None

        # HF disabled - fail
        logger.error("❌ USE_HF_MODEL is false - QWEN model disabled")
        return None

    # ------------------------------------------------------------------
    # Hugging Face local model path
    # ------------------------------------------------------------------

    def _hf_suggest(self, page_html: str, failed_locator: tuple, element_description: str):
        """Use Hugging Face model with SIMPLIFIED prompt to avoid echo."""
        if not self.hf_model or not self.hf_tokenizer:
            logger.error("HF model not loaded")
            return None

        loc_type, loc_value = failed_locator
        soup = BeautifulSoup(page_html, "lxml")
        desc = element_description.lower()

        # Extract elements by type
        buttons = soup.find_all("button")
        inputs = soup.find_all("input")
        selects = soup.find_all("select")
        all_links = soup.find_all("a", href=True)

        # Sort links by relevance: links whose class/href/text match description keywords come first
        def _link_score(a):
            a_class = " ".join(a.get("class", [])).lower()
            a_href = a.get("href", "").lower()
            a_text = a.get_text(strip=True).lower()
            return sum(
                1 for kw in desc.split()
                if len(kw) > 3 and (kw in a_class or kw in a_href or kw in a_text)
            )

        links = sorted(all_links, key=_link_score, reverse=True)

        # Sort buttons by relevance: buttons whose id/text/class match description keywords come first
        def _btn_score(btn):
            btn_id = btn.get("id", "").lower()
            btn_text = btn.get_text(strip=True).lower()
            btn_class = " ".join(btn.get("class", [])).lower()
            return sum(
                1 for kw in desc.split()
                if len(kw) > 3 and (kw in btn_id or kw in btn_text or kw in btn_class)
            )

        buttons = sorted(buttons, key=_btn_score, reverse=True)

        # Determine priority order based on description keywords
        if any(k in desc for k in ("sort", "dropdown", "select")):
            order = ["select", "button", "input", "link"]
        elif "link" in desc:
            order = ["link", "button", "input", "select"]
        elif any(k in desc for k in ("username", "password", "email", "first name", "last name", "zip", "postal", "input field")):
            order = ["input", "select", "button", "link"]
        else:
            order = ["button", "input", "select", "link"]

        def _btn_entry(btn):
            btn_text = btn.get_text(strip=True)[:40]
            btn_id = btn.get("id", "")
            btn_class = btn.get("class", [])
            label = f"BUTTON id='{btn_id}' text='{btn_text}'"
            if btn_id:
                loc = ("id", btn_id)
            elif btn_class:
                loc = ("css selector", f".{btn_class[0]}")
            else:
                loc = ("css selector", "button")
            return label, loc

        def _inp_entry(inp):
            inp_type = inp.get("type", "text")
            inp_id = inp.get("id", "")
            inp_name = inp.get("name", "")
            inp_placeholder = inp.get("placeholder", "")[:30]
            label = f"INPUT type='{inp_type}' id='{inp_id}' name='{inp_name}' placeholder='{inp_placeholder}'"
            if inp_id:
                loc = ("id", inp_id)
            elif inp_name:
                loc = ("name", inp_name)
            else:
                loc = ("css selector", f"input[type='{inp_type}']")
            return label, loc

        def _sel_entry(sel):
            sel_id = sel.get("id", "")
            sel_class = sel.get("class", [])
            label = f"SELECT id='{sel_id}' class='{' '.join(sel_class)}'"
            if sel_id:
                loc = ("id", sel_id)
            elif sel_class:
                loc = ("css selector", f".{sel_class[0]}")
            else:
                loc = ("css selector", "select")
            return label, loc

        def _lnk_entry(a):
            a_text = a.get_text(strip=True)[:40]
            a_id = a.get("id", "")
            a_class = a.get("class", [])
            a_href = a.get("href", "")[:50]
            label = f"LINK id='{a_id}' class='{' '.join(a_class)}' href='{a_href}' text='{a_text}'"
            if a_id:
                loc = ("id", a_id)
            elif a_class:
                loc = ("css selector", f".{a_class[0]}")
            else:
                loc = ("link text", a_text)
            return label, loc

        pools = {
            "button": [_btn_entry(b) for b in buttons[:8]],
            "input":  [_inp_entry(i) for i in inputs[:8]],
            "select": [_sel_entry(s) for s in selects[:4]],
            "link":   [_lnk_entry(a) for a in links[:6]],
        }

        candidates = []
        candidates_text = ""
        option_num = 1
        for kind in order:
            for label, loc in pools[kind]:
                candidates_text += f"{option_num}. {label}\n"
                candidates.append(loc)
                option_num += 1

        if not candidates:
            logger.warning("❌ No candidates found")
            return None

        # VERY SHORT prompt - avoid model echo
        prompt = (
            f"Pick best selector for: '{element_description}'\n"
            f"Bad: {loc_type}={loc_value}\n"
            f"Options:\n{candidates_text}"
            f"Answer: number only"
        )

        try:
            # Use chat template for instruction-tuned models
            messages = [{"role": "user", "content": prompt}]
            text = self.hf_tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            inputs_tensor = self.hf_tokenizer(text, return_tensors="pt").to(self.hf_model.device)
            input_len = inputs_tensor.input_ids.shape[1]

            with torch.no_grad():
                outputs = self.hf_model.generate(
                    **inputs_tensor,
                    max_new_tokens=5,
                    temperature=0.1,
                    do_sample=False,
                    pad_token_id=self.hf_tokenizer.eos_token_id,
                )

            # Decode only the newly generated tokens (skip the echoed prompt)
            new_tokens = outputs[0][input_len:]
            response = self.hf_tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
            logger.debug(f"🔍 QWEN response: '{response}'")

            numbers = re.findall(r'\d+', response)
            logger.debug(f"🔍 Found numbers: {numbers}")

            if numbers:
                option_idx = int(numbers[0]) - 1
                if 0 <= option_idx < len(candidates):
                    selected_type, selected_value = candidates[option_idx]
                    logger.info(f"✅ QWEN option {option_idx + 1}: {selected_type}='{selected_value}'")
                    return (selected_type, selected_value)

            logger.warning("❌ QWEN no valid option")
            return None

        except Exception as e:
            logger.error(f"❌ HF error: {e}")
            return None
        finally:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    # ------------------------------------------------------------------
    # Response parsing
    # ------------------------------------------------------------------

    def _parse_response(self, text: str):
        """Extract LOCATOR_TYPE and LOCATOR_VALUE from response."""
        t = re.search(r"LOCATOR_TYPE:\s*(.+)", text, re.IGNORECASE)
        v = re.search(r"LOCATOR_VALUE:\s*(.+)", text, re.IGNORECASE)
        if t and v:
            return (t.group(1).strip().lower(), v.group(1).strip().strip("\"'"))
        return None

    # ------------------------------------------------------------------
    # Heuristic fallback (BeautifulSoup — always available)
    # ------------------------------------------------------------------

    def _heuristic_suggest(self, page_html: str, failed_locator: tuple, element_description: str):
        """Use BeautifulSoup to suggest locator (fallback)."""
        soup = BeautifulSoup(page_html, "lxml")
        desc = element_description.lower()
        loc_type, loc_value = failed_locator

        # --- username / text input ---
        if any(k in desc for k in ("username", "user", "email")):
            elem = (soup.find("input", {"type": "text"}) or
                    soup.find("input", {"placeholder": re.compile(r"user|name|email", re.I)}))
            if elem:
                return ("id", elem["id"]) if elem.get("id") else ("name", elem["name"]) if elem.get("name") else None

        # --- password ---
        if "password" in desc:
            elem = soup.find("input", {"type": "password"})
            if elem:
                return ("id", elem["id"]) if elem.get("id") else ("name", elem["name"]) if elem.get("name") else None

        # --- login / submit button ---
        if any(k in desc for k in ("login", "submit", "sign in")):
            elem = (soup.find("input", {"type": "submit"}) or
                    soup.find("button", string=re.compile(r"login|sign in|submit", re.I)))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- add to cart ---
        if "add" in desc and "cart" in desc:
            for btn in soup.find_all("button"):
                text = btn.get_text(strip=True).lower()
                if "add" in text:
                    if btn.get("id"):
                        return ("id", btn["id"])
                    if btn.get("class"):
                        return ("css selector", f".{btn['class'][0]}")

        # --- cart link / icon ---
        if "cart" in desc and "add" not in desc and "checkout" not in desc:
            elem = (soup.find("a", class_=re.compile(r"cart", re.I)) or
                    soup.find(class_=re.compile(r"cart", re.I)))
            if elem:
                classes = elem.get("class", [])
                if classes:
                    return ("css selector", f".{classes[0]}")

        # --- checkout ---
        if ("checkout" in desc and "first" not in desc and "last" not in desc
                and "zip" not in desc and "postal" not in desc
                and "continue" not in desc and "finish" not in desc):
            elem = (soup.find(id=re.compile(r"checkout", re.I)) or
                    soup.find("button", string=re.compile(r"checkout", re.I)))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- sort ---
        if "sort" in desc:
            elem = (soup.find("select", id=re.compile(r"sort", re.I)) or
                    soup.find("select", class_=re.compile(r"sort", re.I)) or
                    soup.find("select"))
            if elem:
                if elem.get("id"):
                    return ("id", elem["id"])
                classes = elem.get("class", [])
                if classes:
                    return ("css selector", f".{classes[0]}")

        # --- first name ---
        if "first" in desc and "name" in desc:
            elem = (soup.find("input", {"id": "first-name"}) or
                    soup.find("input", {"placeholder": re.compile(r"first", re.I)}))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- last name ---
        if "last" in desc and "name" in desc:
            elem = (soup.find("input", {"id": "last-name"}) or
                    soup.find("input", {"placeholder": re.compile(r"last", re.I)}))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- zip / postal ---
        if any(k in desc for k in ("zip", "postal")):
            elem = (soup.find("input", id=re.compile(r"postal|zip", re.I)) or
                    soup.find("input", {"placeholder": re.compile(r"zip|postal", re.I)}))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- continue ---
        if "continue" in desc:
            elem = soup.find(id=re.compile(r"continue", re.I))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- finish ---
        if "finish" in desc:
            elem = soup.find(id=re.compile(r"finish", re.I))
            if elem and elem.get("id"):
                return ("id", elem["id"])

        # --- generic: partial ID match ---
        keywords = [w for w in re.split(r"[-_. ]", loc_value.lstrip(".#")) if len(w) > 2]
        for tag in soup.find_all(id=True):
            tag_id = tag["id"].lower()
            if any(kw.lower() in tag_id for kw in keywords):
                return ("id", tag["id"])

        return None
