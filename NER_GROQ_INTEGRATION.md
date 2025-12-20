# NER + Groq API Integration

## Overview

This integration adds automatic PII (Personally Identifiable Information) detection and filtering to the Groq API service. Every query sent to the Groq API is first processed through the NER PII Filter service, which detects and masks sensitive information before forwarding the sanitized query to the Groq LLM.

## Architecture

```
User Request → Groq API (port 15001)
                    ↓
              NER PII Filter (port 5000)
                    ↓ (sanitized query)
              Groq LLM Service
                    ↓
              Response → User
```

## Services

### 1. NER PII Filter Service
- **Port**: 5000
- **Container**: `pii-filter`
- **Features**:
  - LLM-based PII detection using Ollama (qwen2.5:1.5b)
  - Pattern-based detection with regex
  - Tokenization via CyborgDB API
  - Detects: PERSON, EMAIL, PHONE, AADHAAR, PAN, EMPLOYEE_ID, IP_ADDRESS, PASSWORDS, etc.

### 2. Groq API Service
- **Port**: 15001
- **Container**: `groq-api-service`
- **Features**:
  - Automatic PII filtering for all queries
  - Support for multiple Groq models
  - Streaming and non-streaming responses
  - Optional NER bypass with `skip_ner` flag

### 3. Supporting Services
- **pii-lookup-api** (port 5555): Tokenization service
- **pii-cyborgdb** (port 8000): CyborgDB service
- **postgres** (port 5430): Database

## Network Configuration

All services are connected via the `cyborg-server-client_pii-network` Docker bridge network, enabling internal service discovery:

- `pii-filter` → accessible as `http://pii-filter:5000`
- `pii-lookup-api` → accessible as `http://pii-lookup-api:5555`
- `groq-api-service` → accessible as `http://groq-api-service:15001`
- Host Ollama → accessible via `http://host.docker.internal:11434`

## API Endpoints

### Groq API with NER Integration

#### POST /api/query
Execute a query with automatic PII filtering.

**Request:**
```json
{
  "model": "llama-3.3-70b-versatile",
  "query": "My name is John Doe and my email is john@example.com",
  "skip_ner": false  // optional, default: false
}
```

**Response:**
```json
{
  "success": true,
  "original_query": "My name is John Doe and my email is john@example.com",
  "filtered_query": "My name is [PERSON] and my email is [EMAIL]",
  "response": "...",
  "ner_metadata": {
    "ner_used": true,
    "entities_removed": 2,
    "detection_strategy": "llm_based"
  }
}
```

#### POST /api/query/stream
Stream query response with PII filtering.

### NER API Endpoints

#### POST /filter
Filter PII from text.

**Request:**
```json
{
  "text": "My phone is 9876543210",
  "user_id": "optional_user_id"
}
```

**Response:**
```json
{
  "success": true,
  "original_text": "My phone is 9876543210",
  "filtered_text": "My phone is phone_token_1",
  "entities_removed": 1,
  "detection_strategy": "llm_based",
  "entities": [...]
}
```

#### GET /health
Health check endpoint.

#### GET /config
Get current PII filter configuration.

## Setup and Deployment

### Prerequisites

1. **Ollama** running on host system listening on `0.0.0.0:11434`
   ```bash
   # Configure Ollama (one-time setup)
   ./configure_ollama_docker.sh
   ```

2. **Environment Variables**
   - Create `.env` file in `groq-api-project/`:
     ```env
     GROQ_API_KEY=your_groq_api_key
     NER_API_URL=http://pii-filter:5000
     NER_ENABLED=true
     ```

### Starting Services

#### Start All Services
```bash
# 1. Start CyborgDB and supporting services
cd cyborg-server-client
docker compose up -d

# 2. Start NER service
cd ../NER-recognition
docker compose up -d

# 3. Start Groq API
cd ../groq-api-project
docker compose up -d
```

#### Or use the start script
```bash
./start-services.sh
```

### Stopping Services
```bash
cd groq-api-project && docker compose down
cd ../NER-recognition && docker compose down
cd ../cyborg-server-client && docker compose down
```

## Testing

### Quick Test
```bash
./test_ner_groq_integration.sh
```

### Manual Testing

1. **Test NER directly:**
```bash
curl -X POST http://localhost:5000/filter \
  -H "Content-Type: application/json" \
  -d '{"text": "My name is Alice and email is alice@test.com"}'
```

2. **Test Groq with PII:**
```bash
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "Hi, I am Bob Smith. My phone is 9876543210. Help me with Python."
  }'
```

3. **Test without NER:**
```bash
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "What is machine learning?",
    "skip_ner": true
  }'
```

## Configuration

### NER Configuration (NER-recognition/.env)

```env
# Detection Strategy
DETECTION_STRATEGY=llm_based  # Options: pattern_based, llm_based, hybrid

# LLM Configuration
LLM_ENABLED=true
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:1.5b
LLM_BASE_URL=http://host.docker.internal:11434

# Tokenization
ENABLE_TOKENIZATION=true
TOKENIZATION_API_URL=http://pii-lookup-api:5555/lookup

# Detection Thresholds
PRESIDIO_SCORE_THRESHOLD=0.3
```

### Groq Configuration (groq-api-project/.env)

```env
PORT=15001
GROQ_API_KEY=your_api_key
NER_API_URL=http://pii-filter:5000
NER_ENABLED=true  # Set to false to disable NER filtering
```

## Monitoring

### Check Service Health
```bash
# NER Service
curl http://localhost:5000/health

# Check logs
docker logs pii-filter --tail 50
docker logs groq-api-service --tail 50
```

### View Network Connections
```bash
docker network inspect cyborg-server-client_pii-network
```

## Troubleshooting

### NER Service Not Accessible
- Check if container is running: `docker ps | grep pii-filter`
- Verify network: `docker network inspect cyborg-server-client_pii-network`
- Check logs: `docker logs pii-filter`

### Ollama Connection Issues
- Verify Ollama is listening on all interfaces: `netstat -tlnp | grep 11434`
- Check `host.docker.internal` resolution: `docker exec pii-filter getent hosts host.docker.internal`
- Reconfigure if needed: `./configure_ollama_docker.sh`

### Tokenization Failures
- Ensure `pii-lookup-api` is running: `docker ps | grep pii-lookup-api`
- Check CyborgDB: `curl http://localhost:8000/health`
- Create dictionary if missing: `cd cyborg-server-client && python create_dictionary.py`

## Performance Considerations

- **LLM Processing**: LLM-based detection takes ~5-30 seconds depending on query length
- **Pattern Detection**: Faster (~1-2 seconds) but less accurate
- **Hybrid Mode**: Best balance of speed and accuracy
- **Tokenization**: Adds ~1-2 seconds per request

## Security

- PII is never stored by the Groq API
- Original queries can be logged for debugging (disable in production)
- Tokenized values are stored in CyborgDB for reversibility
- LLM (Ollama) runs locally for privacy

## Development

### Rebuild Services
```bash
# Rebuild NER
cd NER-recognition
docker compose up --build -d

# Rebuild Groq API
cd ../groq-api-project
docker compose up --build -d
```

### Add New PII Types
Edit `NER-recognition/pii_config.py` to add custom patterns and recognizers.

## License

See individual project licenses.
