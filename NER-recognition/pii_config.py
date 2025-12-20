"""
Configuration file for PII Filter System
Reads configuration from .env file
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_bool(key: str, default: bool = False) -> bool:
    """Convert string environment variable to boolean"""
    value = os.getenv(key, str(default)).lower()
    return value in ('true', '1', 'yes', 'on')

def get_int(key: str, default: int) -> int:
    """Convert string environment variable to integer"""
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default

def get_float(key: str, default: float) -> float:
    """Convert string environment variable to float"""
    try:
        return float(os.getenv(key, str(default)))
    except ValueError:
        return default

# ============================================================================
# DETECTION STRATEGY
# ============================================================================
DETECTION_STRATEGY = os.getenv("DETECTION_STRATEGY", "hybrid")

# ============================================================================
# LLM CONFIGURATION
# ============================================================================
LLM_CONFIG = {
    "enabled": get_bool("LLM_ENABLED", True),
    "provider": os.getenv("LLM_PROVIDER", "ollama"),
    "model": os.getenv("LLM_MODEL", "qwen2.5:1.5b"),
    "base_url": os.getenv("LLM_BASE_URL", "http://localhost:11434"),
    "api_key": os.getenv("LLM_API_KEY", ""),
    "temperature": get_float("LLM_TEMPERATURE", 0.1),
    "max_tokens": get_int("LLM_MAX_TOKENS", 500),
    "timeout": get_int("LLM_TIMEOUT", 30),
}

# ============================================================================
# PATTERN-BASED NER CONFIGURATION
# ============================================================================

# Indian PII Patterns
INDIAN_PII_PATTERNS = {
    "AADHAAR": {
        "regex": os.getenv("PATTERN_AADHAAR", r"\b\d{4}\s\d{4}\s\d{4}\b|\b\d{12}\b"),
        "score": get_float("PATTERN_AADHAAR_SCORE", 0.9),
        "replacement": os.getenv("REPLACE_AADHAAR", "[AADHAR]"),
    },
    "PAN": {
        "regex": os.getenv("PATTERN_PAN", r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b"),
        "score": get_float("PATTERN_PAN_SCORE", 0.9),
        "replacement": os.getenv("REPLACE_PAN", "[PAN]"),
    },
    "EMPLOYEE_ID": {
        "regex": os.getenv("PATTERN_EMPLOYEE_ID", r"\bEMP-\d{4}-\d{4}\b"),
        "score": get_float("PATTERN_EMPLOYEE_ID_SCORE", 0.85),
        "replacement": os.getenv("REPLACE_EMPLOYEE_ID", "[EMP_ID]"),
    },
}

# Context-aware name detection patterns
NAME_DETECTION_PATTERNS = {
    "name_introduction": [
        r'\b(?:I am|my name is|this is|called|name:|named)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        r'\b(?:I am|my name is|this is|called|name:|named)\s+([a-z]+(?:\s+[a-z]+)?)\b',
    ],
    "contextual_names": [
        r'\bBut\s+([a-z]+)\s+is\b',
        r'\bContact\s+(?:Dr\.?\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
    ],
    "capitalized_pairs": r'\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b',
    "full_names_with_initials": r'\b(?:Dr\.?\s+)?([A-Z](?:\s+[A-Z])*\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',
}

# Words to exclude from PERSON detection (false positives)
EXCLUDED_PERSON_KEYWORDS = {
    "aadhaar", "aadhar", "pan", "employee", "email", "phone", "contact",
    "customer", "details", "the", "a", "an", "is", "was", "he", "she",
    "it", "this", "that", "there", "march", "may", "april", "june", "july"
}

# Month names that might be confused with person names
MONTH_NAMES = {
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december"
}

# ============================================================================
# MASKING/ANONYMIZATION CONFIGURATION
# ============================================================================

ANONYMIZATION_OPERATORS = {
    "PERSON": {
        "type": "mask",
        "params": {
            "chars_to_mask": get_int("MASK_PERSON_CHARS", 8),
            "masking_char": os.getenv("MASK_PERSON_CHAR", "*"),
            "from_end": get_bool("MASK_PERSON_FROM_END", False)
        }
    },
    "PHONE_NUMBER": {
        "type": "replace",
        "params": {"new_value": os.getenv("REPLACE_PHONE", "[PHONE]")}
    },
    "EMAIL_ADDRESS": {
        "type": "replace",
        "params": {"new_value": os.getenv("REPLACE_EMAIL", "[EMAIL]")}
    },
    "AADHAAR": {
        "type": "replace",
        "params": {"new_value": os.getenv("REPLACE_AADHAAR", "[AADHAR]")}
    },
    "PAN": {
        "type": "replace",
        "params": {"new_value": os.getenv("REPLACE_PAN", "[PAN]")}
    },
    "EMPLOYEE_ID": {
        "type": "replace",
        "params": {"new_value": os.getenv("REPLACE_EMPLOYEE_ID", "[EMP_ID]")}
    },
}

# ============================================================================
# PRESIDIO CONFIGURATION
# ============================================================================

PRESIDIO_CONFIG = {
    "score_threshold": get_float("PRESIDIO_SCORE_THRESHOLD", 0.3),
    "language": os.getenv("PRESIDIO_LANGUAGE", "en"),
}

# ============================================================================
# HYBRID MODE CONFIGURATION
# ============================================================================

HYBRID_CONFIG = {
    "use_llm_for_ambiguous": get_bool("HYBRID_USE_LLM_FOR_AMBIGUOUS", True),
    "confidence_threshold": get_float("HYBRID_CONFIDENCE_THRESHOLD", 0.7),
    "llm_fallback_enabled": get_bool("HYBRID_LLM_FALLBACK_ENABLED", True),
}

# ============================================================================
# LOGGING & DEBUGGING
# ============================================================================

DEBUG_MODE = get_bool("DEBUG_MODE", False)
LOG_LLM_CALLS = get_bool("LOG_LLM_CALLS", False)

# ============================================================================
# TOKENIZATION API CONFIGURATION
# ============================================================================

ENABLE_TOKENIZATION = get_bool("ENABLE_TOKENIZATION", False)
TOKENIZATION_API_URL = os.getenv("TOKENIZATION_API_URL", "http://localhost:5555/lookup")
TOKENIZATION_API_TIMEOUT = get_int("TOKENIZATION_API_TIMEOUT", 5)
TOKENIZATION_FALLBACK_ENABLED = get_bool("TOKENIZATION_FALLBACK_ENABLED", True)

# ============================================================================
# PERFORMANCE
# ============================================================================

ENABLE_CACHE = get_bool("ENABLE_CACHE", False)
CACHE_TTL = get_int("CACHE_TTL", 3600)
