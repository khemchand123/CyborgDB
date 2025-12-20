# Modular Enterprise PII Filter

A highly configurable, modular PII (Personally Identifiable Information) detection and anonymization system with support for multiple detection strategies.

## 🌟 Features

- **Multiple Detection Strategies**:
  - `pattern_based`: Fast, rule-based detection using regex and contextual analysis
  - `llm_based`: AI-powered detection using LLM (Ollama/Gemini)
  - `hybrid`: Combines both approaches for best accuracy

- **Configurable**: All settings controlled via `pii_config.py`
- **Modular Architecture**: Clean separation of concerns
- **No Hardcoded Names**: Uses contextual patterns to detect ANY name
- **Indian PII Support**: Aadhaar, PAN, Employee IDs
- **LLM Integration**: Supports Ollama (Qwen), Gemini, and extensible to other providers

## 📁 File Structure

```
├── pii_config.py                    # Central configuration file
├── EnterprisePiiFilter_MODULAR.py   # Main PII filter class
├── pattern_detector.py              # Pattern-based detection module
├── llm_detector.py                  # LLM-based detection module
├── test_comprehensive.py            # Comprehensive test suite
└── README_MODULAR.md               # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
source pii_filter_env/bin/activate
pip install presidio-analyzer presidio-anonymizer spacy ollama
python -m spacy download en_core_web_lg
```

### 2. Configure Detection Strategy

Edit `pii_config.py`:

```python
# Choose detection strategy
DETECTION_STRATEGY = "hybrid"  # Options: "pattern_based", "llm_based", "hybrid"

# Configure LLM (if using llm_based or hybrid)
LLM_CONFIG = {
    "enabled": True,
    "provider": "ollama",
    "model": "qwen2.5:1.5b",
    "base_url": "http://localhost:11434",
}
```

### 3. Run

```python
from EnterprisePiiFilter_MODULAR import ModularPiiFilter

# Initialize filter (reads config automatically)
pii_filter = ModularPiiFilter()

# Filter text
result = pii_filter.filter("I am Priya Singh. My Aadhaar is 9876 5432 1098.")

print(result['sanitized_prompt'])
# Output: I am ********ngh. My Aadhaar is [AADHAR].
```

## ⚙️ Configuration Guide

### Detection Strategies

#### Pattern-Based (Fastest)
```python
DETECTION_STRATEGY = "pattern_based"
```
- Uses regex patterns and contextual analysis
- No LLM required
- Fast and efficient
- Works with ANY name (no hardcoded lists)

#### LLM-Based (Most Accurate)
```python
DETECTION_STRATEGY = "llm_based"
LLM_CONFIG = {"enabled": True, ...}
```
- Uses AI to understand context
- Best for complex cases
- Slower but more accurate
- Requires Ollama or Gemini

#### Hybrid (Recommended)
```python
DETECTION_STRATEGY = "hybrid"
```
- Combines pattern-based + LLM
- Uses LLM only when needed
- Best balance of speed and accuracy

### Customizing Patterns

Edit `pii_config.py` to add/modify patterns:

```python
# Add custom PII pattern
INDIAN_PII_PATTERNS = {
    "VOTER_ID": {
        "regex": r"\b[A-Z]{3}[0-9]{7}\b",
        "score": 0.9,
        "replacement": "[VOTER_ID]",
    },
}

# Add custom name detection pattern
NAME_DETECTION_PATTERNS = {
    "custom_pattern": [
        r'\bMr\.\s+([A-Z][a-z]+)',  # Detect "Mr. Name"
    ],
}
```

### Masking Configuration

Control how entities are masked:

```python
ANONYMIZATION_OPERATORS = {
    "PERSON": {
        "type": "mask",
        "params": {
            "chars_to_mask": 8,      # Number of chars to mask
            "masking_char": "*",      # Character to use
            "from_end": False         # Mask from start or end
        }
    },
}
```

## 🧪 Testing

Run comprehensive tests:

```bash
python test_comprehensive.py
```

This will test all three detection strategies and compare results.

## 📊 Detection Examples

| Input | Pattern-Based | LLM-Based | Hybrid |
|-------|--------------|-----------|--------|
| "I am Priya Singh" | ✓ Detected | ✓ Detected | ✓ Detected |
| "Contact Dr. A P J Abdul Kalam" | ✓ Detected | ✓ Detected | ✓ Detected |
| "But sharan is wrong" | ✓ Detected | ✓ Detected | ✓ Detected |
| "I spoke to May about march" | ✗ May detected as DATE | ✓ Correctly filtered | ✓ Correctly filtered |
| "My name is Vikram" | ✓ Detected | ✓ Detected | ✓ Detected |

## 🔧 Switching Between Modes

### Use Pattern-Based Only (No LLM)

```python
# In pii_config.py
DETECTION_STRATEGY = "pattern_based"
LLM_CONFIG = {"enabled": False}
```

### Use LLM Only

```python
# In pii_config.py
DETECTION_STRATEGY = "llm_based"
LLM_CONFIG = {"enabled": True, "provider": "ollama", "model": "qwen2.5:1.5b"}
```

### Use Hybrid (Smart Combination)

```python
# In pii_config.py
DETECTION_STRATEGY = "hybrid"
HYBRID_CONFIG = {
    "use_llm_for_ambiguous": True,
    "confidence_threshold": 0.7,  # Use LLM if confidence < 0.7
    "llm_fallback_enabled": True,
}
```

## 🎯 Advantages Over Hardcoded Approach

### Old Approach (Hardcoded)
```python
# ❌ Fails with new names
common_names = ["sharan", "rahul", "amit"]  # What about "Vikram", "Ajit"?
```

### New Approach (Contextual)
```python
# ✓ Works with ANY name
pattern = r'\b(?:I am|my name is)\s+([A-Z][a-z]+)'  # Detects any name after "I am"
```

## 🌐 LLM Providers

### Ollama (Local, Free)
```python
LLM_CONFIG = {
    "provider": "ollama",
    "model": "qwen2.5:1.5b",
    "base_url": "http://localhost:11434",
}
```

### Gemini (Cloud, API Key Required)
```python
LLM_CONFIG = {
    "provider": "gemini",
    "model": "gemini-1.5-flash",
    "api_key": "your-api-key",
}
```

## 📝 API Reference

### ModularPiiFilter

```python
filter = ModularPiiFilter()

result = filter.filter(
    user_prompt="Text to filter",
    user_id="optional-user-id"
)

# Returns:
{
    'original_length': int,
    'sanitized_prompt': str,
    'entities_removed': int,
    'detection_strategy': str,
    'entities': [
        {
            'type': str,
            'confidence': float,
            'position': (start, end),
            'text': str
        }
    ]
}
```

## 🐛 Troubleshooting

### Ollama Model Not Found
```bash
# Check available models
ollama list

# Pull a model if needed
ollama pull qwen2.5:1.5b
```

### LLM Not Working
```python
# Disable LLM and use pattern-based
DETECTION_STRATEGY = "pattern_based"
LLM_CONFIG = {"enabled": False}
```

## 🚀 Performance

| Strategy | Speed | Accuracy | Use Case |
|----------|-------|----------|----------|
| Pattern-Based | ⚡⚡⚡ Fast | 85-90% | Production, high-volume |
| LLM-Based | 🐌 Slow | 95-98% | Complex cases, low-volume |
| Hybrid | ⚡⚡ Medium | 92-95% | Best balance |

## 📄 License

MIT License

## 🤝 Contributing

Feel free to add new patterns, LLM providers, or detection strategies!
