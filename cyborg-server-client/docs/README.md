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
    - `user_id`: The ID of the user uploading the document.

### Example `curl` Command
```bash
curl -X POST https://backend.lehana.in/cyborgdb/upload_attachment \
  -F "file=@/home/khem-chand/Hackathon/cyborg/cyborg-server-client/docs/output.pdf" \
  -F "document_type=aadhar card" \
  -F "user_id=user123"
```

### Success Response (200 OK)
```json
{
  "chunks": 12,
  "file_id": "e73a5ee4-f421-4867-b774-570aed955369",
  "user_id": "user123",
  "message": "Attachment indexed successfully"
}
```

---

---

## 2. Get User Documents

Retrieve a list of all documents uploaded by a specific user.

### Endpoint
`POST /get_user_documents`

### Request Format
- **Content-Type**: `application/json`
- **Body**:
    ```json
    {
      "user_id": "user123"
    }
    ```

### Example `curl` Command
```bash
curl -X POST https://backend.lehana.in/cyborgdb/get_user_documents \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123"
  }'
```

### Success Response (200 OK)
```json
{
  "count": 1,
  "documents": [
    {
      "chunk_index": 0,
      "document_type": "aadhar card",
      "file_id": "e73a5ee4-f421-4867-b774-570aed955369",
      "filename": "output.pdf",
      "filetype": "pdf",
      "matching_text": "Extracted text content from this chunk...",
      "page_number": 1
    }
  ],
  "user_id": "user123"
}
```

---

## 3. Search Attachment

Search for attachments by text query and user_id. Returns matching document chunks sorted by relevance (distance).

### Endpoint
`POST /search_attachment`

### Request Format
- **Content-Type**: `application/json`
- **Body**:
    ```json
    {
      "text": "search query string",
      "user_id": "user123"
    }
    ```

### Example `curl` Command
```bash
curl -X POST https://backend.lehana.in/cyborgdb/search_attachment \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a sample PDF generated using Python. You can add multiple lines easily. ReportLab is fast and reliable.",
    "user_id": "user123"
  }'
```

### Success Response (200 OK)
```json
{
  "count": 1,
  "query": "Khem",
  "user_id": "user123",
  "results": [
    {
      "chunk_index": 0,
      "distance": 0.47,
      "document_type": "aadhar card",
      "file_id": "e73a5ee4-f421-4867-b774-570aed955369",
      "filename": "output.pdf",
      "filetype": "pdf",
      "matching_text": "Hello Khem, this is the matching text...",
      "page_number": 1
    }
  ]
}
```

### Error Response (404 Not Found)
```json
{
  "error": "No matching document found"
}
```
