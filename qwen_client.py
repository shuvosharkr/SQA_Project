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
        self.hf_model_name = hf_model or os.getenv("HF_MODEL_NAME", r"I:\models\Qwen2.5-Coder-3B-Instruct")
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
        if self.hf_loaded or not self.use_hf:
            return False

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
        Suggest a new locator using fallback chain.
        
        Returns (locator_type, locator_value) or None if no suggestion found.
        """
        # Try HF model
        if self.use_hf:
            logger.info("🤖 Trying Hugging Face model...")
            if self._load_hf_model():
                result = self._hf_suggest(page_html, failed_locator, element_description)
                if result:
                    return result
                logger.warning("⚠️  HF model failed — falling back to heuristics")

        # Fallback to heuristics (always available)
        logger.info("🔧 Using BeautifulSoup heuristics...")
        return self._heuristic_suggest(page_html, failed_locator, element_description)

    # ------------------------------------------------------------------
    # Hugging Face local model path
    # ------------------------------------------------------------------

    def _hf_suggest(self, page_html: str, failed_locator: tuple, element_description: str):
        """Use Hugging Face model to suggest locator."""
        if not self.hf_model or not self.hf_tokenizer:
            logger.error("HF model not loaded")
            return None

        loc_type, loc_value = failed_locator
        html_snippet = page_html[:2000]  # Reduced to ensure token count is manageable

        prompt = (
            f"Find a CSS or ID selector for: {element_description}\n"
            f"Current broken locator: {loc_type}={loc_value}\n\n"
            f"HTML snippet:\n{html_snippet}\n\n"
            f"Output format:\n"
            f"LOCATOR_TYPE: id\n"
            f"LOCATOR_VALUE: my-element\n\n"
            f"Now find the correct selector. Respond only with LOCATOR_TYPE and LOCATOR_VALUE lines."
        )

        try:
            inputs = self.hf_tokenizer(prompt, return_tensors="pt").to(self.hf_model.device)

            with torch.no_grad():
                outputs = self.hf_model.generate(
                    **inputs,
                    max_new_tokens=100,
                    temperature=0.6,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.hf_tokenizer.eos_token_id
                )

            response = self.hf_tokenizer.decode(outputs[0], skip_special_tokens=True)
            logger.debug(f"HF response: {response[:150]}")

            result = self._parse_response(response)
            if result:
                logger.info(f"✅ HF suggested: {result}")
            return result

        except Exception as e:
            logger.error(f"❌ HF model error: {e}")
            return None
        finally:
            # Clean up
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
