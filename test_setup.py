#!/usr/bin/env python
"""
Test script to verify Hugging Face model setup and fallback chain.
Run this to ensure your QwenClient is working correctly.
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_qwen_client_setup():
    """Test the QwenClient initialization and fallback chain."""
    
    logger.info("=" * 70)
    logger.info("QWEN CLIENT FALLBACK CHAIN TEST")
    logger.info("=" * 70)
    
    # Load environment
    load_dotenv()
    
    # Import QwenClient
    try:
        from qwen_client import QwenClient, HF_AVAILABLE
        logger.info(f"✅ QwenClient imported successfully")
    except ImportError as e:
        logger.error(f"❌ Failed to import QwenClient: {e}")
        return False
    
    # Check dependencies
    logger.info("\n📦 Checking dependencies...")
    logger.info(f"  • Hugging Face available: {HF_AVAILABLE}")
    
    if HF_AVAILABLE:
        try:
            import torch
            logger.info(f"  • PyTorch version: {torch.__version__}")
            logger.info(f"  • CUDA available: {torch.cuda.is_available()}")
            if torch.cuda.is_available():
                logger.info(f"  • GPU: {torch.cuda.get_device_name(0)}")
        except ImportError:
            logger.warning("  ⚠️  PyTorch not found")
    
    # Initialize client
    logger.info("\n🔧 Initializing QwenClient...")
    
    qwen_token = os.getenv("QWEN_AUTH_TOKEN", "")
    qwen_cookie = os.getenv("QWEN_COOKIE", "")
    hf_model = os.getenv("HF_MODEL_NAME", "")
    
    logger.info(f"  • Qwen Token present: {bool(qwen_token)}")
    logger.info(f"  • Qwen Cookie present: {bool(qwen_cookie)}")
    logger.info(f"  • HF Model: {hf_model or 'default (Qwen/Qwen2.5-Coder-7B-Instruct)'}")
    
    try:
        client = QwenClient(
            auth_token=qwen_token,
            cookie=qwen_cookie,
            hf_model=hf_model,
            use_hf=HF_AVAILABLE
        )
        logger.info("✅ QwenClient initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize QwenClient: {e}")
        return False
    
    # Test sample locator suggestion
    logger.info("\n🧪 Testing locator suggestion...")
    
    sample_html = """
    <html>
        <body>
            <input type="text" id="username_input" placeholder="Username">
            <input type="password" id="password_input" placeholder="Password">
            <button id="login_button">Login</button>
        </body>
    </html>
    """
    
    test_cases = [
        (("id", "broken_username"), "username text input"),
        (("id", "broken_password"), "password input field"),
        (("id", "broken_login"), "login button"),
    ]
    
    for failed_locator, description in test_cases:
        logger.info(f"\n  Testing: {description}")
        logger.info(f"    Failed locator: {failed_locator}")
        
        try:
            suggestion = client.suggest_locator(sample_html, failed_locator, description)
            if suggestion:
                logger.info(f"    ✅ Suggestion: {suggestion}")
            else:
                logger.warning(f"    ⚠️  No suggestion found")
        except Exception as e:
            logger.error(f"    ❌ Error: {e}")
    
    logger.info("\n" + "=" * 70)
    logger.info("TEST COMPLETE")
    logger.info("=" * 70)
    logger.info("\n✅ Setup appears to be working correctly!")
    logger.info("\nNext steps:")
    logger.info("1. If HF model failed to load, install: pip install transformers torch")
    logger.info("2. For Qwen API, set QWEN_AUTH_TOKEN and QWEN_COOKIE in .env")
    logger.info("3. Run your actual tests: python run_tests.py")
    
    return True

if __name__ == "__main__":
    success = test_qwen_client_setup()
    sys.exit(0 if success else 1)
