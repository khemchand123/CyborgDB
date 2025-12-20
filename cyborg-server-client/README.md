# PII Lookup Service

A high-performance, encrypted PII (Personally Identifiable Information) lookup service powered by CyborgDB. This service allows you to store PII-to-token mappings in an encrypted vector database and perform fuzzy lookups with confidence scores.

## Architecture

- **PostgreSQL**: Stores the encrypted vector index.
- **CyborgDB Service**: Handles encrypted vector operations and embeddings.
- **PII Lookup API**: A Flask-based wrapper providing RESTful endpoints for dictionary management and lookups.

---

## Getting Started

### Prerequisites
- Docker and Docker Compose installed.

### Installation & Setup
1. **Start the services**:
   ```bash
   docker compose up -d
   ```
   This will start Postgres, CyborgDB, and the PII Lookup API.

2. **Verify Health**:
   ```bash
   curl https://backend.lehana.in/cyborgdb/health
   ```
   Expected response: `{"index_loaded": true, "service": "pii-lookup-api", "status": "healthy"}`

---

## API Documentation

### 1. Dictionary Insertion API
Add or update PII-to-token mappings in the encrypted dictionary.

- **Endpoint**: `POST /insert`
- **Content-Type**: `application/json`

#### Example Request
```bash
curl -X POST https://backend.lehana.in/cyborgdb/insert \
  -H "Content-Type: application/json" \
  -d '{
    "dict": [
      { "key": "ram", "value": "name_1" },
      { "key": "9099999999", "value": "phone_token_1" }
    ]
  }'
```

#### Success Response (200 OK)
```json
{
  "message": "Successfully inserted 2 items.",
  "count": 2
}
```

#### Failure Response (400 Bad Request)
- Returned if the request body is malformed or missing required fields.

---

### 2. PII Lookup API
Perform a fuzzy search for a PII value to retrieve its associated token.

- **Endpoint**: `POST /lookup`
- **Content-Type**: `application/json`

#### Example Request
```bash
curl -X POST https://backend.lehana.in/cyborgdb/lookup \
  -H "Content-Type: application/json" \
  -d '{
    "pii": "ram"
  }'
```

#### Success Response (200 OK)
Returned when a match is found within the distance threshold.
```json
{
  "code": 200,
  "input": "ram",
  "token": "name_1",
  "confidence": 1.0,
  "distance": 0.0
}
```

#### Not Found Response (200 OK)
Returned when no match is found or the best match exceeds the distance threshold.
```json
{
  "code": 400,
  "input": "ram1",
  "error": "Token not found in dictionary"
}
```

---

### 3. Attachment APIs
Upload, index, and search sensitive document attachments (PDF/CSV).

- **Endpoints**:
    - `POST /upload_attachment`: Upload and index a document.
    - `POST /get_user_documents`: Retrieve all documents for a user.
    - `POST /search_attachment`: Search across documents by text.

For detailed documentation and examples, see [docs/README.md](docs/README.md).

---

## Fuzzy Matching Logic

The service uses vector embeddings to perform lookups. This allows for "fuzzy" matches where the input doesn't have to be an exact match.

- **Distance Threshold**: Currently set to `0.2`. Matches with a distance greater than this are rejected.
- **Confidence Score**: Calculated as `1.0 - distance`. An exact match has a confidence of `1.0`.

---

## Helper Scripts

### `create_dictionary.py`
A Python script to bulk-insert data into the dictionary via the API.
```bash
python create_dictionary.py
```
*Note: Ensure the API is running at `https://backend.lehana.in/cyborgdb` before running the script.*

---

## Data Persistence
All data is persisted in a Docker volume named `cyborg_postgres_data`. Even if containers are stopped or removed, your dictionary data remains safe.
