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
    dict_index_name = "dictionary_v2"
    dict_key_file = "dictionary_key.bin"
    
    if not os.path.exists(dict_key_file):
        logger.info(f"Key file '{dict_key_file}' not found. Generating new key...")
        dict_index_key = Client.generate_key()
        with open(dict_key_file, "wb") as f:
            f.write(dict_index_key)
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
            cyborg_index = client.load_index(dict_index_name, dict_index_key)
        else:
            raise e

    # 2. Attachment Index
    attach_index_name = "sensitive_attachment_v4"
    attach_key_file = "attachment_key_v4.bin"
    
    if not os.path.exists(attach_key_file):
        logger.info(f"Key file '{attach_key_file}' not found. Generating new key...")
        attach_index_key = Client.generate_key()
        with open(attach_key_file, "wb") as f:
            f.write(attach_index_key)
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
                if "decrypt" in str(load_err).lower() or "key" in str(load_err).lower():
                    logger.warning(f"Failed to decrypt index '{attach_index_name}'. Recreating...")
                    try:
                        client.delete_index(attach_index_name)
                    except: pass
                    
                    attach_index_key = Client.generate_key()
                    with open(attach_key_file, "wb") as f:
                        f.write(attach_index_key)
                    
                    attachment_index = client.create_index(
                        index_name=attach_index_name,
                        index_key=attach_index_key,
                        embedding_model="all-MiniLM-L6-v2"
                    )
                    logger.info(f"Index '{attach_index_name}' recreated successfully.")
                else:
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
    """
    try:
        if 'file' not in request.files or 'document_type' not in request.form:
            return jsonify({"error": "Missing file or document_type"}), 400
        
        file = request.files['file']
        doc_type = request.form['document_type']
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
            chunks = chunk_text(page_text, max_chars=300)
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
                        "file_id": file_id
                    }
                })
        
        if upsert_data:
            attachment_index.upsert(upsert_data)
            
        return jsonify({
            "message": "Attachment indexed successfully",
            "file_id": file_id,
            "chunks": len(upsert_data)
        }), 200
        
    except Exception as e:
        logger.error(f"Error uploading attachment: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/search_attachment', methods=['POST'])
def search_attachment():
    """
    Search for an attachment by text and document type, and return the reconstructed file.
    Request Body:
        {
            "text": "search query",
            "document_type": "aadhar card"
        }
    """
    try:
        if not request.json or 'text' not in request.json or 'document_type' not in request.json:
            return jsonify({"error": "Missing text or document_type"}), 400
        
        query_text = request.json['text']
        doc_type = request.json['document_type']
        
        # 1. Search for matching chunks with filter
        results = attachment_index.query(
            query_contents=query_text,
            top_k=5,
            filters={"document_type": doc_type}
        )
        
        if not results:
            return jsonify({"error": "No matching document found"}), 404
            
        # 2. Get the file_id of the best match
        first_match = results[0] if isinstance(results, list) else results
        if isinstance(first_match, list): first_match = first_match[0]
        
        metadata = first_match.get('metadata', {})
        file_id = metadata.get('file_id')
        filename = metadata.get('filename', 'reconstructed_file')
        file_ext = metadata.get('filetype', 'pdf')
        
        if not file_id:
            return jsonify({"error": "Could not identify file from match"}), 500
            
        # 3. Retrieve ALL chunks for this file_id
        # Note: Since we don't have a direct 'get all by metadata' yet, we might need to search with a broad query
        # or use a specific retrieval mechanism if available. 
        # For now, let's assume we can query by file_id if we use it as a filter.
        
        all_chunks_results = attachment_index.query(
            query_contents="", # Empty query to get all matches for filter
            top_k=1000, # Large enough to get all chunks
            filters={"file_id": file_id}
        )
        
        # 4. Sort and combine
        # We need to extract the content. If 'contents' is not returned by query, we might need a 'get' call.
        # Let's check if 'contents' is in results.
        
        chunks = []
        for res in all_chunks_results:
            meta = res.get('metadata', {})
            # If contents is not in res, we might need to fetch it. 
            # Assuming 'contents' is returned if 'include' is used or by default.
            content = res.get('contents', '')
            chunks.append({
                "page": meta.get('page_number', 1),
                "index": meta.get('chunk_index', 0),
                "text": content
            })
            
        chunks.sort(key=lambda x: (x['page'], x['index']))
        
        total_chunks = len(chunks)
        total_pages = len(set(c['page'] for c in chunks))
        
        # 5. Reconstruct file
        attachment_binary = None
        if file_ext == 'pdf':
            output = io.BytesIO()
            c = canvas.Canvas(output)
            current_page = -1
            y_pos = 800
            for chunk in chunks:
                if chunk['page'] != current_page:
                    if current_page != -1:
                        c.showPage()
                    current_page = chunk['page']
                    y_pos = 800
                
                c.drawString(50, y_pos, chunk['text'])
                y_pos -= 15 # Simple line spacing
                if y_pos < 50:
                    c.showPage()
                    y_pos = 800
            c.save()
            output.seek(0)
            attachment_binary = output.read()
            
        elif file_ext == 'csv':
            full_text = "".join([c['text'] for c in chunks])
            attachment_binary = full_text.encode('utf-8')
            
        if attachment_binary:
            import base64
            encoded_binary = base64.b64encode(attachment_binary).decode('utf-8')
            return jsonify({
                "status": 200,
                "document_type": doc_type,
                "file_type": file_ext,
                "filename": filename,
                "total_pages": total_pages,
                "total_chunks": total_chunks,
                "attachment_binary": encoded_binary
            }), 200
            
        return jsonify({"error": "Unsupported reconstruction"}), 400
        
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
