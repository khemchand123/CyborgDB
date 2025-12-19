# Attachment Indexing and Search APIs

This document provides details for the attachment indexing and search APIs implemented in the Cyborg PII service. These APIs allow for secure, encrypted storage and retrieval of sensitive documents (PDF/CSV).

## 1. Upload Attachment

Uploads a document, extracts its text, chunks it, and stores it in the encrypted CyborgDB index with metadata.

### Endpoint
`POST /upload_attachment`

### Request Format
- **Content-Type**: `multipart/form-data`
- **Parameters**:
    - `file`: The PDF or CSV file to upload.
    - `document_type`: Type of document (e.g., `aadhar card`, `credit card`, `score card`).

### Example `curl` Command
```bash
curl -X POST http://localhost:5555/upload_attachment \
  -F "file=@/home/khem-chand/Downloads/FF/sample_aadhaar.pdf" \
  -F "document_type=aadhar card"
```

### Success Response (200 OK)
```json
{
  "chunks": 12,
  "file_id": "e73a5ee4-f421-4867-b774-570aed955369",
  "message": "Attachment indexed successfully"
}
```

---

## 2. Search Attachment

Searches for a document based on a text query and document type, and returns the reconstructed file.

### Endpoint
`POST /search_attachment`

### Request Format
- **Content-Type**: `application/json`
- **Body**:
    ```json
    {
      "text": "search query string",
      "document_type": "aadhar card"
    }
    ```

### Example `curl` Command
```bash
curl -X POST http://localhost:5555/search_attachment \
  -H "Content-Type: application/json" \
  -d '{
    "text": "123 Sample Street, Sample City, Sample State - 000000",
    "document_type": "aadhar card"
  }' \
  --output reconstructed_document.pdf
```

### Success Response (200 OK)
```json
{
  "status": 200,
  "document_type": "aadhar card",
  "file_type": "pdf",
  "filename": "sample_aadhaar.pdf",
  "total_pages": 2,
  "total_chunks": 12,
  "attachment_binary": "base64_encoded_binary_data..."
}
```

### Error Response (404 Not Found)
```json
{
  "error": "No matching document found"
}
```
