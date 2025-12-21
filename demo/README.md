# CyborgDB — Privacy-First AI Assistant Platform

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Enabled-blue.svg)](https://docker.com)
[![Hackathon](https://img.shields.io/badge/CyborgDB-Hackathon%202025-orange.svg)](https://www.hackerearth.com/challenges/hackathon/cyborg/)

> **Secure LLM querying with automatic PII detection, tokenization, and encrypted vector storage. Zero sensitive data ever reaches external AI systems.**

[Pitch Deck](PITCH.md) · [API Documentation](#api-reference) · [Quick Start](#quick-start) · [Architecture](#architecture)

---

## Overview

CyborgDB is a **privacy-first AI assistant platform** that enables organizations to leverage powerful LLMs without exposing sensitive data. Built for the [CyborgDB Hackathon 2025](https://www.hackerearth.com/challenges/hackathon/cyborg/), this platform demonstrates encrypted vector search for sensitive data protection.

### The Problem

Organizations need LLMs for productivity but face critical blockers:

- **70% of AI projects** killed in legal/compliance review
- Vector databases are **fully invertible** — breached embeddings = reconstructed data
- Healthcare, finance, and enterprise can't risk PII exposure

### Our Solution

```
User Query → Hybrid NER Detection → CyborgDB Tokenization → Anonymized Query → LLM → Safe Response
              (Pattern + LLM)         (Encrypted Storage)      (Zero PII)
```

> [!IMPORTANT]
> CyborgDB ensures **zero PII transmission** to external LLM providers while maintaining full query context and response quality.

---

## Features

- **Hybrid PII Detection** — Pattern-based + LLM-powered detection for 97%+ accuracy
- **Encrypted Token Storage** — AES-256-GCM encryption via CyborgDB
- **Reversible Anonymization** — Tokens can be de-tokenized for authorized users
- **Sensitive Document Vault** — Upload and search encrypted PDFs, CSVs, and text files
- **Multi-model Support** — Works with Groq, OpenAI, and local Ollama models
- **Compliance Ready** — HIPAA, PCI-DSS, GDPR, SOC 2 compliant by design

### Supported PII Types

| Category | Examples |
|----------|----------|
| Personal | Names, DOB, Gender |
| Contact | Email, Phone, Address |
| Financial | Credit Cards, Bank Accounts |
| Indian IDs | Aadhaar (12-digit), PAN |
| Credentials | Passwords, API Keys |
| Employment | Employee IDs, Salaries |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CyborgDB Platform                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌───────────────┐     ┌───────────────┐     ┌───────────────┐         │
│  │   Frontend    │     │  NER Filter   │     │  Groq Gateway │         │
│  │   Portal      │────▶│   Service     │────▶│   Service     │         │
│  │   :5000       │     │   :5000       │     │   :15001      │         │
│  └───────────────┘     └───────────────┘     └───────────────┘         │
│                               │                      │                  │
│                               ▼                      ▼                  │
│                        ┌───────────────┐     ┌───────────────┐         │
│                        │   CyborgDB    │     │  Groq Cloud   │         │
│                        │   Encrypted   │     │  llama-3.3    │         │
│                        │   :8000       │     │  -70b         │         │
│                        └───────────────┘     └───────────────┘         │
│                               │                                         │
│                               ▼                                         │
│                        ┌───────────────┐                                │
│                        │  PostgreSQL   │                                │
│                        │   :5430       │                                │
│                        └───────────────┘                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
INPUT:  "Hi, I'm Rajesh Kumar. Email: rajesh@techcorp.com, Phone: 9876543210"
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ STEP 1: NER Detection                                                   │
│ Pattern + LLM → Detects: PERSON, EMAIL, PHONE                          │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ STEP 2: CyborgDB Tokenization                                           │
│ "Rajesh Kumar" → person_token_123 (encrypted, fuzzy-matched)           │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ STEP 3: Anonymization                                                   │
│ OUTPUT: "Hi, I'm [PERSON]. Email: [EMAIL], Phone: [PHONE]"             │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ STEP 4: LLM Query                                                       │
│ Groq (llama-3.3-70b) receives ANONYMIZED query — NO PII transmitted!   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.9+
- Ollama (for local LLM detection)
- Groq API key (for LLM responses)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/cyborgdb-privacy-platform.git
cd cyborgdb-privacy-platform

# Configure Ollama for Docker access
./configure_ollama_docker.sh

# Start all services
./start-services.sh
```

### Configuration

Create `.env` files in each service directory:

**groq-api-project/.env**
```env
GROQ_API_KEY=your_groq_api_key
NER_API_URL=http://pii-filter:5000
NER_ENABLED=true
PORT=15001
```

**NER-recognition/.env**
```env
DETECTION_STRATEGY=hybrid
LLM_ENABLED=true
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:1.5b
LLM_BASE_URL=http://host.docker.internal:11434
ENABLE_TOKENIZATION=true
TOKENIZATION_API_URL=http://pii-lookup-api:5555/lookup
```

**cyborg-server-client/.env**
```env
CYBORG_BASE_URL=http://localhost:8000
CYBORG_API_KEY=your_api_key
```

### Verify Installation

```bash
# Check all services are running
docker ps

# Test health endpoints
curl http://localhost:5000/health      # NER Service
curl http://localhost:15001/health     # Groq Gateway
curl http://localhost:5555/health      # CyborgDB Lookup
```

---

## API Reference

### Query with PII Filtering

Send queries through the Groq gateway with automatic PII anonymization.

**Endpoint:** `POST /api/query`

```bash
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "Hi, I am Bob Smith. My phone is 9876543210. Help me with Python."
  }'
```

**Response:**
```json
{
  "success": true,
  "original_query": "Hi, I am Bob Smith. My phone is 9876543210...",
  "filtered_query": "Hi, I am [PERSON]. My phone is [PHONE]. Help me with Python.",
  "response": "I'd be happy to help you with Python!...",
  "ner_metadata": {
    "ner_used": true,
    "entities_removed": 2,
    "detection_strategy": "hybrid"
  }
}
```

> [!TIP]
> Use `"skip_ner": true` to bypass PII filtering for non-sensitive queries.

### Direct NER Filtering

Filter PII from text without LLM processing.

**Endpoint:** `POST /filter`

```bash
curl -X POST http://localhost:5000/filter \
  -H "Content-Type: application/json" \
  -d '{"text": "My name is Alice and email is alice@test.com"}'
```

**Response:**
```json
{
  "success": true,
  "original_text": "My name is Alice and email is alice@test.com",
  "filtered_text": "My name is [PERSON] and email is [EMAIL]",
  "entities_removed": 2,
  "detection_strategy": "hybrid"
}
```

### Token Lookup

Retrieve tokenized values from the encrypted dictionary.

**Endpoint:** `POST /lookup`

```bash
curl -X POST http://localhost:5555/lookup \
  -H "Content-Type: application/json" \
  -d '{"pii": "Rajesh Kumar"}'
```

**Response:**
```json
{
  "code": 200,
  "input": "Rajesh Kumar",
  "token": "person_token_123",
  "confidence": 0.97,
  "distance": 0.03
}
```

### Upload Sensitive Document

Store encrypted documents for secure search.

**Endpoint:** `POST /upload_attachment`

```bash
curl -X POST http://localhost:5555/upload_attachment \
  -F "file=@sensitive_report.pdf" \
  -F "document_type=medical" \
  -F "user_id=user_123"
```

### Insert Dictionary Entries

Add PII-to-token mappings to the encrypted store.

**Endpoint:** `POST /insert`

```bash
curl -X POST http://localhost:5555/insert \
  -H "Content-Type: application/json" \
  -d '{
    "dict": [
      {"key": "John Doe", "value": "person_token_1"},
      {"key": "9876543210", "value": "phone_token_1"}
    ],
    "user_id": "admin"
  }'
```

---

## Detection Strategies

CyborgDB supports three detection strategies:

| Strategy | Speed | Accuracy | Best For |
|----------|-------|----------|----------|
| `pattern_based` | Fast (~1-2s) | Good | Structured data (IDs, emails) |
| `llm_based` | Slow (~5-30s) | Excellent | Context-aware detection |
| `hybrid` | Medium (~5-10s) | Best | Production workloads |

Configure via `DETECTION_STRATEGY` environment variable.

---

## Security & Compliance

### Multi-Layer Protection

| Layer | Protection |
|-------|------------|
| **Detection** | Pattern + LLM + Presidio |
| **Tokenization** | Encrypted key-value mappings |
| **Storage** | AES-256-GCM encryption |
| **Transmission** | Zero PII to external LLMs |
| **Access** | User-based token scoping |
| **Audit** | Complete entity logging |

### Compliance Standards

- **HIPAA** — PHI protection for healthcare AI
- **PCI-DSS** — Payment card data isolation
- **GDPR** — Right to erasure, data minimization
- **SOC 2** — Audit trails, access controls
- **IT Act (India)** — Aadhaar, PAN protection

---

## Project Structure

### File Index

#### Documentation

| File | Purpose | When to Read |
|------|---------|--------------|
| [README.md](README.md) | Project overview | Start here |
| [PITCH.md](PITCH.md) | Hackathon pitch deck | Business case |
| [NER_GROQ_INTEGRATION.md](NER_GROQ_INTEGRATION.md) | Integration guide | Setup & debugging |

#### Core Services

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| [NER-recognition/](NER-recognition/) | PII detection service | `EnterprisePiiFilter_MODULAR.py`, `pii_config.py` |
| [cyborg-server-client/](cyborg-server-client/) | CyborgDB tokenization API | `pii_lookup_api.py`, `create_dictionary.py` |
| [groq-api-project/](groq-api-project/) | Groq LLM gateway | `app.py`, `src/routes/` |
| [frontend/](frontend/) | Web portal | `app.py`, `index.html` |

#### Configuration

| File | Purpose |
|------|---------|
| `NER-recognition/.env` | Detection strategy, LLM settings |
| `groq-api-project/.env` | Groq API key, NER integration |
| `cyborg-server-client/.env` | Database credentials |

#### Scripts

| File | Purpose |
|------|---------|
| [start-services.sh](start-services.sh) | Start all Docker services |
| [configure_ollama_docker.sh](configure_ollama_docker.sh) | Configure Ollama for Docker |
| [test_ner_groq_integration.sh](test_ner_groq_integration.sh) | Integration tests |

---

## Development

### Starting Services Individually

```bash
# CyborgDB and PostgreSQL
cd cyborg-server-client && docker compose up -d

# NER Filter Service
cd NER-recognition && docker compose up -d

# Groq API Gateway
cd groq-api-project && docker compose up -d

# Frontend Portal
cd frontend && python app.py
```

### Rebuilding Services

```bash
# Rebuild with fresh images
cd NER-recognition && docker compose up --build -d

# View logs
docker logs pii-filter --tail 50
docker logs groq-api-service --tail 50
```

### Adding Custom PII Types

Edit [NER-recognition/pii_config.py](NER-recognition/pii_config.py):

```python
INDIAN_PII_PATTERNS = {
    "CUSTOM_ID": {
        "regex": r"\bCUST-\d{6}\b",
        "score": 0.9,
        "replacement": "[CUSTOM_ID]",
    },
    # ... existing patterns
}
```

---

## Troubleshooting

### NER Service Not Accessible

```bash
# Check container status
docker ps | grep pii-filter

# Verify network
docker network inspect cyborg-server-client_pii-network

# Check logs
docker logs pii-filter
```

### Ollama Connection Issues

```bash
# Verify Ollama is listening on all interfaces
netstat -tlnp | grep 11434

# Reconfigure for Docker
./configure_ollama_docker.sh
```

### Tokenization Failures

```bash
# Ensure CyborgDB is running
curl http://localhost:8000/health

# Create dictionary if missing
cd cyborg-server-client && python create_dictionary.py
```

> [!NOTE]
> For detailed troubleshooting, see [NER_GROQ_INTEGRATION.md](NER_GROQ_INTEGRATION.md#troubleshooting).

---

## Performance

| Metric | Value |
|--------|-------|
| PII Detection Accuracy | 97%+ |
| Pattern-based Latency | ~1-2 seconds |
| Hybrid Latency | ~5-10 seconds |
| Token Lookup | <50ms |
| Concurrent Requests | 100+ |

---

## Use Cases

### Healthcare: HIPAA-Compliant Medical Chatbot

```python
# Patient data safely anonymized
query = "Patient John Smith, DOB 03/15/1980, diagnosed with diabetes"
# → "Patient [PERSON], DOB [DATE], diagnosed with [CONDITION]"
```

### Finance: Fraud Detection

```python
# Transaction analysis without data exposure
query = "Review transactions for card ending 4532, account holder Jane Doe"
# → "Review transactions for card ending [CARD], account holder [PERSON]"
```

### Enterprise: HR Automation

```python
# Salary analysis without exposing compensation
query = "Compare salary of EMP-2024-0145 ($85,000) with department average"
# → "Compare salary of [EMP_ID] ([SALARY]) with department average"
```

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

## Acknowledgments

- [CyborgDB](https://cyborgdb.co) for encrypted vector database technology
- [Presidio](https://microsoft.github.io/presidio/) for PII detection framework
- [Groq](https://groq.com) for high-performance LLM inference
- [Ollama](https://ollama.ai) for local LLM support

---

<p align="center">
  Built for <strong>CyborgDB Hackathon 2025</strong><br>
  <em>Building AI Solutions Impervious to Vector Inversion</em>
</p>
