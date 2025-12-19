"""
PII Lookup API - Flask wrapper for CyborgDB Dictionary

Provides a REST API to lookup PII tokens from the encrypted CyborgDB dictionary.
"""

from flask import Flask, request, jsonify
import logging
import os
from cyborgdb import Client
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global index reference
cyborg_index = None

def load_dictionary_index():
    """Load the CyborgDB dictionary index on startup, create if not exists."""
    global cyborg_index
    
    base_url = os.getenv('CYBORG_BASE_URL', 'http://localhost:8000')
    api_key = os.getenv('CYBORG_API_KEY', 'khemchand')
    
    client = Client(
        base_url=base_url,
        api_key=api_key
    )
    
    index_name = "dictionary_v2"
    key_file = "dictionary_key.bin"
    
    if not os.path.exists(key_file):
        # Generate a new key if it doesn't exist
        logger.info(f"Key file '{key_file}' not found. Generating new key...")
        index_key = Client.generate_key()
        with open(key_file, "wb") as f:
            f.write(index_key)
    else:
        with open(key_file, "rb") as f:
            index_key = f.read()
    
    logger.info(f"Initializing index '{index_name}'...")
    try:
        # Try to create first
        logger.info(f"Attempting to create index '{index_name}'...")
        cyborg_index = client.create_index(
            index_name=index_name,
            index_key=index_key,
            embedding_model="all-MiniLM-L6-v2"
        )
        logger.info("Index created successfully.")
    except Exception as e:
        if "already exists" in str(e).lower():
            logger.info(f"Index '{index_name}' already exists. Loading it...")
            cyborg_index = client.load_index(index_name, index_key)
            # Verify it's actually there
            cyborg_index.query(query_contents="test", top_k=1)
            logger.info("Index loaded successfully.")
        else:
            # If it's another error (like connection), let it retry in the main loop
            raise e

@app.route('/lookup', methods=['POST'])
def lookup_pii():
    """
    Lookup a PII value and return its token.
    
    Request Body:
        {
            "pii": "ram"  // or "893223432", etc.
        }
    
    Success Response (200):
        {
            "input": "ram",
            "token": "name_1",
            "confidence": 0.999
        }
    
    Not Found Response (404):
        {
            "input": "893223432",
            "error": "Token not found in dictionary"
        }
    """
    try:
        # Validate request
        if not request.json or 'pii' not in request.json:
            return jsonify({
                "error": "Invalid request. Expected JSON with 'pii' field."
            }), 400
        
        pii_value = request.json['pii']
        
        if not isinstance(pii_value, str) or not pii_value.strip():
            return jsonify({
                "error": "PII value must be a non-empty string."
            }), 400
        
        logger.info(f"Lookup request for: '{pii_value}'")
        
        # Query the dictionary index
        results = cyborg_index.query(
            query_contents=pii_value,
            top_k=1
        )
        
        # Process results
        if results:
            # Handle potential list-of-lists format
            first_result = results[0] if isinstance(results, list) else results
            if isinstance(first_result, list):
                first_result = first_result[0]
            
            if first_result and 'id' in first_result:
                distance = first_result.get('distance', 1.0)
                token = first_result['id']
                confidence = 1.0 - distance  # Convert distance to confidence
                
                logger.info(f"Top match: '{token}' (distance: {distance:.4f}, confidence: {confidence:.4f})")
                
                # Only return if it's a reasonable match (distance < 0.8)
                if distance < 0.2:
                    logger.info(f"Accepting match: '{token}'")
                    return jsonify({
                        "input": pii_value,
                        "token": token,
                        "confidence": round(confidence, 3),
                        "distance": round(distance, 4),
                        "code": 200
                    }), 200
                else:
                    logger.info(f"Rejecting match: '{token}' (distance too high)")
        
        # No match found
        logger.info(f"No token found for: '{pii_value}'")
        return jsonify({
            "input": pii_value,
            "error": "Token not found in dictionary",
            "code": 400
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing lookup: {e}")
        return jsonify({
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/insert', methods=['POST'])
def insert_pii():
    """
    Insert or update PII-to-token mappings in the dictionary.
    
    Request Body:
        {
            "dict": [
                {"key": "ram", "value": "name_1"},
                {"key": "9099999", "value": "phoneNumber"}
            ]
        }
    
    Success Response (200):
        {
            "message": "Successfully inserted 2 items.",
            "count": 2
        }
    """
    try:
        # Validate request
        if not request.json or 'dict' not in request.json:
            return jsonify({
                "error": "Invalid request. Expected JSON with 'dict' field."
            }), 400
        
        items = request.json['dict']
        if not isinstance(items, list):
            return jsonify({
                "error": "'dict' field must be a list of objects."
            }), 400
        
        # Transform items to CyborgDB format: {"id": "value", "contents": "key"}
        # Note: We use 'key' as contents (what we search for) and 'value' as id (what we return)
        upsert_data = []
        for item in items:
            if 'key' not in item or 'value' not in item:
                return jsonify({
                    "error": "Each item in 'dict' must have 'key' and 'value' fields."
                }), 400
            
            upsert_data.append({
                "id": str(item['value']),
                "contents": str(item['key'])
            })
        
        if not upsert_data:
            return jsonify({
                "message": "No items to insert.",
                "count": 0
            }), 200
            
        logger.info(f"Inserting {len(upsert_data)} items into dictionary...")
        cyborg_index.upsert(upsert_data)
        logger.info("Insertion complete.")
        
        return jsonify({
            "message": f"Successfully inserted {len(upsert_data)} items.",
            "count": len(upsert_data)
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing insertion: {e}")
        return jsonify({
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "pii-lookup-api",
        "index_loaded": cyborg_index is not None
    }), 200

if __name__ == '__main__':
    import time
    import sys
    
    max_retries = 30
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            load_dictionary_index()
            logger.info("Starting PII Lookup API on port 5555...")
            app.run(host='0.0.0.0', port=5555, debug=False)
            break
        except FileNotFoundError as e:
            logger.error(f"Failed to start API: {e}")
            sys.exit(1)
        except Exception as e:
            if attempt < max_retries - 1:
                logger.warning(f"Failed to load index (attempt {attempt + 1}/{max_retries}): {e}")
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                logger.error(f"Failed to start API after {max_retries} attempts: {e}")
                sys.exit(1)
