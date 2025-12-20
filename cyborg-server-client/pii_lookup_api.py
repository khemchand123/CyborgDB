"""
PII Lookup API - Flask wrapper for CyborgDB Dictionary

Provides a REST API to lookup PII tokens from the encrypted CyborgDB dictionary.
Also supports sensitive document attachment indexing and search.
"""

from flask import Flask, request, jsonify, send_file
import logging
import os
import io
import uuid
import csv
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from cyborgdb import Client
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global index references
cyborg_index = None
attachment_index = None

def load_cyborg_indices():
    """Load the CyborgDB indices on startup, create if not exists."""
    global cyborg_index, attachment_index
    
    base_url = os.getenv('CYBORG_BASE_URL', 'http://localhost:8000')
    api_key = os.getenv('CYBORG_API_KEY', 'khemchand')
    
    client = Client(
        base_url=base_url,
        api_key=api_key
    )
    
    # 1. Dictionary Index
    dict_index_name = "dictionary_v15"
    dict_key_file = "keys/dictionary_key_v15.bin"
    dict_key_generated = False
    
    if not os.path.exists(dict_key_file):
        logger.info(f"Key file '{dict_key_file}' not found. Generating new key...")
        dict_index_key = Client.generate_key()
        with open(dict_key_file, "wb") as f:
            f.write(dict_index_key)
        dict_key_generated = True
    else:
        with open(dict_key_file, "rb") as f:
            dict_index_key = f.read()
    
    try:
        logger.info(f"Initializing index '{dict_index_name}'...")
        cyborg_index = client.create_index(
            index_name=dict_index_name,
            index_key=dict_index_key,
            embedding_model="all-MiniLM-L6-v2"
        )
    except Exception as e:
        if "already exists" in str(e).lower():
            if dict_key_generated:
                logger.warning(f"Index '{dict_index_name}' exists but we have a new key. Switching to new index name not implemented, please clear DB or rename index manually.")
                # We can't delete without the old key usually.
                # For now, let's try to load and if it fails, we are stuck unless we change name.
                # But since we changed name to v3, we are fresh.
                cyborg_index = client.load_index(dict_index_name, dict_index_key)
            else:
                cyborg_index = client.load_index(dict_index_name, dict_index_key)
        else:
            raise e

    # 2. Attachment Index
    attach_index_name = "sensitive_attachment_v17"
    attach_key_file = "keys/attachment_key_v17.bin"
    attach_key_generated = False
    
    if not os.path.exists(attach_key_file):
        logger.info(f"Key file '{attach_key_file}' not found. Generating new key...")
        attach_index_key = Client.generate_key()
        with open(attach_key_file, "wb") as f:
            f.write(attach_index_key)
        attach_key_generated = True
    else:
        with open(attach_key_file, "rb") as f:
            attach_index_key = f.read()
            
    try:
        logger.info(f"Initializing index '{attach_index_name}'...")
        attachment_index = client.create_index(
            index_name=attach_index_name,
            index_key=attach_index_key,
            embedding_model="all-MiniLM-L6-v2"
        )
        logger.info(f"Index '{attach_index_name}' created successfully.")
    except Exception as e:
        if "already exists" in str(e).lower():
            logger.info(f"Index '{attach_index_name}' already exists. Loading...")
            try:
                attachment_index = client.load_index(attach_index_name, attach_index_key)
                # Test if we can actually use it
                attachment_index.query(query_contents="test", top_k=1)
                logger.info(f"Index '{attach_index_name}' loaded and verified.")
            except Exception as load_err:
                logger.error(f"Failed to load/verify index '{attach_index_name}': {load_err}")
                raise load_err
        else:
            logger.error(f"Failed to create index '{attach_index_name}': {e}")
            raise e

def load_pdf_text(stream):
    reader = PdfReader(stream)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages.append((i + 1, text))
    return pages  # list of (page_number, text)

def chunk_text(text, max_chars=300):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunks.append(text[start:end])
        start = end
    return chunks

@app.route('/lookup', methods=['POST'])
def lookup_pii():
    try:
        if not request.json or 'pii' not in request.json:
            return jsonify({"error": "Invalid request. Expected JSON with 'pii' field."}), 400
        
        pii_value = request.json['pii']
        results = cyborg_index.query(query_contents=pii_value, top_k=1)
        
        if results:
            first_result = results[0] if isinstance(results, list) else results
            if isinstance(first_result, list): first_result = first_result[0]
            
            if first_result and 'id' in first_result:
                distance = first_result.get('distance', 1.0)
                token = first_result['id']
                confidence = 1.0 - distance
                
                if distance < 0.2:
                    return jsonify({
                        "input": pii_value,
                        "token": token,
                        "confidence": round(confidence, 3),
                        "distance": round(distance, 4),
                        "code": 200
                    }), 200
        
        return jsonify({"input": pii_value, "error": "Token not found in dictionary", "code": 400}), 200
    except Exception as e:
        logger.error(f"Error processing lookup: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/insert', methods=['POST'])
def insert_pii():
    try:
        if not request.json or 'dict' not in request.json:
            return jsonify({"error": "Invalid request. Expected JSON with 'dict' field."}), 400
        
        items = request.json['dict']
        upsert_data = []
        for item in items:
            upsert_data.append({"id": str(item['value']), "contents": str(item['key'])})
        
        if upsert_data:
            cyborg_index.upsert(upsert_data)
        
        return jsonify({"message": f"Successfully inserted {len(upsert_data)} items.", "count": len(upsert_data)}), 200
    except Exception as e:
        logger.error(f"Error processing insertion: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/upload_attachment', methods=['POST'])
def upload_attachment():
    """
    Upload and index a document attachment.
    Form Data:
        file: The PDF or CSV file
        document_type: 'aadhar card', 'credit card', 'score card'
        user_id: The ID of the user uploading the document
    """
    
    try:
        if 'file' not in request.files or 'document_type' not in request.form or 'user_id' not in request.form:
            return jsonify({"error": "Missing file, document_type, or user_id"}), 400
        
        file = request.files['file']
        doc_type = request.form['document_type']
        user_id = request.form['user_id']
        filename = file.filename
        file_id = str(uuid.uuid4())
        file_ext = filename.split('.')[-1].lower()
        
        content = file.read()
        pages = []
        
        if file_ext == 'pdf':
            pages = load_pdf_text(io.BytesIO(content))
        elif file_ext == 'csv':
            text = content.decode('utf-8')
            pages = [(1, text)]
        else:
            return jsonify({"error": "Unsupported file type. Use PDF or CSV."}), 400
            
        upsert_data = []
        for page_num, page_text in pages:
            chunks = chunk_text(page_text, max_chars=500)
            for i, chunk in enumerate(chunks):
                chunk_id = f"{file_id}_{page_num}_{i}"
                upsert_data.append({
                    "id": chunk_id,
                    "contents": chunk,
                    "metadata": {
                        "filename": filename,
                        "filetype": file_ext,
                        "document_type": doc_type,
                        "page_number": page_num,
                        "chunk_index": i,
                        "file_id": file_id,
                        "user_id": user_id,
                        "text": chunk
                    }
                })
        
        if upsert_data:
            attachment_index.upsert(upsert_data)
            
        return jsonify({
            "message": "Attachment indexed successfully",
            "file_id": file_id,
            "user_id": user_id,
            "chunks": len(upsert_data)
        }), 200
        
    except Exception as e:
        logger.error(f"Error uploading attachment: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/get_user_documents', methods=['POST'])
def get_user_documents():
    """
    Get all documents for a specific user_id.
    JSON Body:
        user_id: The ID of the user
    """
    try:
        data = request.get_json()
        if not data or 'user_id' not in data:
            return jsonify({"error": "Missing user_id"}), 400
            
        user_id = data['user_id']
        
        # Query to get all chunks for this user
        results = attachment_index.query(
            query_contents="", # Empty query to match filter
            top_k=1000, # Fetch enough to likely cover all chunks.
            filters={"user_id": user_id},
            include=["metadata"]
        )
        
        # Format all chunks for the user
        user_chunks = []
        for item in results:
            meta = item.get('metadata', {})
            user_chunks.append({
                "file_id": meta.get('file_id'),
                "filename": meta.get('filename'),
                "document_type": meta.get('document_type'),
                "filetype": meta.get('filetype'),
                "page_number": meta.get('page_number'),
                "chunk_index": meta.get('chunk_index'),
                "matching_text": meta.get('text', '')
            })
        
        return jsonify({
            "user_id": user_id,
            "documents": user_chunks,
            "count": len(user_chunks)
        }), 200

    except Exception as e:
        logger.error(f"Error getting user documents: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/search_attachment', methods=['POST'])
def search_attachment():
    """
    Search for attachments by text query and user_id.
    Returns documents sorted by relevance (distance).
    
    JSON Body:
        text: The search query
        user_id: The ID of the user
    """
    try:
        data = request.get_json()
        if not data or 'text' not in data or 'user_id' not in data:
            return jsonify({"error": "Missing text or user_id"}), 400
            
        query_text = data['text']
        user_id = data['user_id']
        
        # 1. Search in the index with user_id filter
        results = attachment_index.query(
            query_contents=query_text,
            top_k=50, # Fetch enough candidates
            filters={"user_id": user_id},
            include=["metadata", "contents"]
        )
        
        # 2. Format Response (No distance filtering)
        filtered_results = []
        
        for item in results:
            distance = item.get('distance', 1.0) # Default high if missing
            meta = item.get('metadata', {})
            # Retrieve text from metadata since cyborgdb client ignores top-level 'contents'
            matching_text = meta.get('text', '')
            
            filtered_results.append({
                "file_id": meta.get('file_id'),
                "filename": meta.get('filename'),
                "document_type": meta.get('document_type'),
                "filetype": meta.get('filetype'),
                "page_number": meta.get('page_number'),
                "chunk_index": meta.get('chunk_index'),
                "distance": distance,
                "matching_text": matching_text
            })
        
        # Sort by distance (best match first)
        filtered_results.sort(key=lambda x: x['distance'])
        
        return jsonify({
            "query": query_text,
            "user_id": user_id,
            "count": len(filtered_results),
            "results": filtered_results
        }), 200

    except Exception as e:
        logger.error(f"Error searching attachment: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "pii-lookup-api",
        "index_loaded": cyborg_index is not None,
        "attachment_index_loaded": attachment_index is not None
    }), 200

if __name__ == '__main__':
    import time
    import sys
    
    max_retries = 30
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            load_cyborg_indices()
            logger.info("Starting PII Lookup API on port 5555...")
            app.run(host='0.0.0.0', port=5555, debug=False)
            break
        except Exception as e:
            if attempt < max_retries - 1:
                logger.warning(f"Failed to load indices (attempt {attempt + 1}/{max_retries}): {e}")
                time.sleep(retry_delay)
            else:
                logger.error(f"Failed to start API after {max_retries} attempts: {e}")
                sys.exit(1)
